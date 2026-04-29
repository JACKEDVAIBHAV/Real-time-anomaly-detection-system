"""
Detection Server - Receives data from Raspberry Pi and performs analysis
"""

import sys
import os

# Ensure sibling server modules and ml/ modules are importable
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)        # server/
sys.path.insert(0, os.path.join(_ROOT, 'ml'))  # ml/ (for feature_extractor, models)

import socket
import json
import yaml
import logging
import threading
import time
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit

from realtime_detector import RealtimeDetector
from alert_manager import AlertManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('detection_server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('DetectionServer')

# Flask app for dashboard
app = Flask(__name__)
app.config['SECRET_KEY'] = 'raspberry-pi-security-2026'
socketio = SocketIO(app, cors_allowed_origins="*")


class DetectionServer:
    """Server that receives and analyzes data from Raspberry Pi"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = os.path.join(_ROOT, 'config.yaml')
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
        self.host = self.config['server']['host']
        self.port = self.config['server']['port']
        self.dashboard_port = self.config['server']['dashboard_port']
        
        # Initialize components
        model_path = self.config['detection'].get('model_path')
        threshold = self.config['detection'].get('threshold', 0.7)
        
        self.detector = RealtimeDetector(model_path, threshold)
        self.alert_manager = AlertManager(self.config)
        
        # Server state
        self.running = False
        self.server_socket = None
        self.client_socket = None
        
        # Statistics
        self.stats = {
            'packets_received': 0,
            'flows_analyzed': 0,
            'alerts_generated': 0,
            'start_time': None,
            'last_update': None
        }
        
        # Store latest data for dashboard
        self.latest_metrics = {}
        self.latest_flows = []
        
    def start_server(self):
        """Start the TCP server - loops to re-accept connections after disconnect"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            self.server_socket.settimeout(1.0)  # Allow checking self.running
            
            logger.info(f"Server listening on {self.host}:{self.port}")
            self.running = True
            self.stats['start_time'] = time.time()
            
            # Accept loop — re-accepts after every disconnect
            while self.running:
                logger.info("Waiting for Raspberry Pi connection...")
                try:
                    self.client_socket, client_address = self.server_socket.accept()
                except socket.timeout:
                    continue  # Check self.running and try again
                    
                logger.info(f"Connected to Raspberry Pi: {client_address}")
                
                # Start receiving data (blocks until disconnect)
                self.receive_data()
                
                # Clean up client socket after disconnect
                if self.client_socket:
                    try:
                        self.client_socket.close()
                    except:
                        pass
                    self.client_socket = None
                    
                logger.info("Raspberry Pi disconnected. Waiting for reconnection...")
            
        except Exception as e:
            logger.error(f"Server error: {e}")
        finally:
            self.cleanup()
            
    def receive_data(self):
        """Receive and process data from Raspberry Pi"""
        while self.running:
            try:
                # Read length prefix (4 bytes)
                length_bytes = self.client_socket.recv(4)
                if not length_bytes:
                    logger.warning("Connection closed by client")
                    break
                    
                message_length = int.from_bytes(length_bytes, byteorder='big')
                
                # Read message
                message_data = b''
                while len(message_data) < message_length:
                    chunk = self.client_socket.recv(min(message_length - len(message_data), 4096))
                    if not chunk:
                        break
                    message_data += chunk
                    
                # Parse JSON
                data_packet = json.loads(message_data.decode('utf-8'))
                
                # Process data
                self.process_data(data_packet)
                
                self.stats['packets_received'] += 1
                self.stats['last_update'] = time.time()
                
            except Exception as e:
                logger.error(f"Error receiving data: {e}")
                break
                
    def process_data(self, data_packet):
        """Process received data packet"""
        try:
            packet_type = data_packet.get('type')
            
            if packet_type == 'monitoring_data':
                # Extract components
                system_metrics = data_packet.get('system_metrics', {})
                flow_features = data_packet.get('flow_features', [])
                alerts = data_packet.get('alerts', [])
                
                # Store latest data
                self.latest_metrics = system_metrics
                self.latest_flows = flow_features
                
                # ML-based anomaly detection
                if flow_features:
                    ml_alerts = self.detector.detect_anomalies(flow_features)
                    alerts.extend(ml_alerts)
                    self.stats['flows_analyzed'] += len(flow_features)
                    
                # Process alerts
                for alert in alerts:
                    self.alert_manager.process_alert(alert)
                    self.stats['alerts_generated'] += 1
                    
                    # Send to dashboard via WebSocket
                    socketio.emit('new_alert', alert)
                    
                # Send metrics to dashboard
                dashboard_data = {
                    'timestamp': data_packet.get('timestamp'),
                    'metrics': system_metrics,
                    'flow_count': len(flow_features),
                    'alert_count': len(alerts),
                    'stats': self.stats
                }
                socketio.emit('update_metrics', dashboard_data)
                
                logger.debug(f"Processed: {len(flow_features)} flows, {len(alerts)} alerts")
                
        except Exception as e:
            logger.error(f"Error processing data: {e}")
            
    def cleanup(self):
        """Clean up resources"""
        self.running = False
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
                
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
                
        logger.info("Server stopped")
        
    def get_stats(self):
        """Get server statistics"""
        uptime = time.time() - self.stats['start_time'] if self.stats['start_time'] else 0
        
        return {
            **self.stats,
            'uptime': uptime,
            'alert_stats': self.alert_manager.get_alert_stats()
        }


# Global server instance
server = None


# Flask routes
@app.route('/')
def index():
    """Serve dashboard"""
    return render_template('dashboard.html')


@socketio.on('connect')
def handle_connect():
    """Handle dashboard connection"""
    logger.info("Dashboard client connected")
    
    # Send initial data
    if server:
        emit('update_stats', server.get_stats())
        emit('update_metrics', {
            'metrics': server.latest_metrics,
            'flow_count': len(server.latest_flows)
        })


@socketio.on('request_alerts')
def handle_request_alerts(data):
    """Send recent alerts to dashboard"""
    if server:
        count = data.get('count', 50)
        alerts = server.alert_manager.get_recent_alerts(count)
        emit('alerts_history', {'alerts': alerts})


@app.route('/api/latest')
def api_latest():
    """REST endpoint for live visualization — returns latest features, metrics, alerts"""
    if not server:
        return jsonify({'error': 'Server not initialized'}), 503

    recent_alerts = server.alert_manager.get_recent_alerts(20)
    # Serialize alerts (they may have non-serializable fields)
    safe_alerts = []
    for a in recent_alerts:
        safe_alerts.append({
            'type': a.get('type', 'unknown'),
            'severity': a.get('severity', 'LOW'),
            'message': a.get('message', ''),
            'timestamp': a.get('timestamp', 0),
        })

    return jsonify({
        'timestamp': time.time(),
        'system_metrics': server.latest_metrics,
        'flow_features': server.latest_flows,
        'alerts': safe_alerts,
        'stats': {
            'packets_received': server.stats.get('packets_received', 0),
            'flows_analyzed': server.stats.get('flows_analyzed', 0),
            'alerts_generated': server.stats.get('alerts_generated', 0),
            'uptime': time.time() - server.stats['start_time'] if server.stats.get('start_time') else 0,
        },
        'connected': server.client_socket is not None,
    })


def start_dashboard():
    """Start the dashboard web server"""
    logger.info(f"Starting dashboard on port {server.dashboard_port}")
    socketio.run(app, host='0.0.0.0', port=server.dashboard_port, allow_unsafe_werkzeug=True)


def main():
    global server
    
    # Create server
    server = DetectionServer()
    
    # Start dashboard in separate thread
    dashboard_thread = threading.Thread(target=start_dashboard, daemon=True)
    dashboard_thread.start()
    
    logger.info("=" * 60)
    logger.info("Real-Time Attack Detection Server")
    logger.info("=" * 60)
    logger.info(f"Dashboard: http://localhost:{server.dashboard_port}")
    logger.info(f"Listening for Raspberry Pi on port {server.port}")
    logger.info("=" * 60)
    
    # Start server (blocking)
    try:
        server.start_server()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        server.cleanup()


if __name__ == '__main__':
    main()
