"""
Raspberry Pi Monitoring Components
Monitors SSH logs, system metrics, and network activity
"""

import re
import time
import psutil
from collections import defaultdict, deque
from datetime import datetime, timedelta

class SSHMonitor:
    """Monitor SSH authentication attempts for brute force detection"""
    
    def __init__(self, log_file='/var/log/auth.log'):
        self.log_file = log_file
        self.failed_attempts = defaultdict(list)
        self.threshold = 5  # Failed attempts threshold
        self.time_window = 300  # 5 minutes
        self.last_position = 0
        
    def check_brute_force(self):
        """Check for SSH brute force attempts"""
        alerts = []
        
        try:
            with open(self.log_file, 'r') as f:
                f.seek(self.last_position)
                new_lines = f.readlines()
                self.last_position = f.tell()
                
                for line in new_lines:
                    # Look for failed password attempts
                    if 'Failed password' in line or 'Invalid user' in line:
                        # Extract IP address
                        ip_match = re.search(r'from (\d+\.\d+\.\d+\.\d+)', line)
                        if ip_match:
                            ip = ip_match.group(1)
                            timestamp = time.time()
                            self.failed_attempts[ip].append(timestamp)
                            
                            # Clean old attempts
                            self.failed_attempts[ip] = [
                                t for t in self.failed_attempts[ip] 
                                if timestamp - t < self.time_window
                            ]
                            
                            # Check if threshold exceeded
                            if len(self.failed_attempts[ip]) >= self.threshold:
                                alerts.append({
                                    'type': 'ssh_brute_force',
                                    'severity': 'high',
                                    'source_ip': ip,
                                    'attempts': len(self.failed_attempts[ip]),
                                    'message': f'SSH brute force detected from {ip}: {len(self.failed_attempts[ip])} failed attempts'
                                })
                                
        except FileNotFoundError:
            pass  # Log file doesn't exist yet
        except Exception as e:
            print(f"Error reading SSH logs: {e}")
            
        return alerts


class PortScanDetector:
    """Detect port scanning activity"""
    
    def __init__(self):
        self.connection_attempts = defaultdict(lambda: defaultdict(set))
        self.time_window = 60  # 1 minute
        self.port_threshold = 10  # Number of different ports
        
    def add_connection(self, src_ip, dst_port, timestamp=None):
        """Record a connection attempt"""
        if timestamp is None:
            timestamp = time.time()
            
        # Add port to the set of ports accessed by this IP
        self.connection_attempts[src_ip]['ports'].add(dst_port)
        self.connection_attempts[src_ip]['last_seen'] = timestamp
        
    def check_port_scan(self):
        """Check for port scanning patterns"""
        alerts = []
        current_time = time.time()
        
        ips_to_remove = []
        
        for src_ip, data in self.connection_attempts.items():
            # Clean old entries
            if current_time - data['last_seen'] > self.time_window:
                ips_to_remove.append(src_ip)
                continue
                
            # Check if port scan threshold exceeded
            if len(data['ports']) >= self.port_threshold:
                alerts.append({
                    'type': 'port_scan',
                    'severity': 'medium',
                    'source_ip': src_ip,
                    'ports_scanned': len(data['ports']),
                    'message': f'Port scan detected from {src_ip}: {len(data["ports"])} different ports accessed'
                })
                ips_to_remove.append(src_ip)
                
        # Clean up
        for ip in ips_to_remove:
            del self.connection_attempts[ip]
            
        return alerts


class SystemMetricsCollector:
    """Collect system metrics from Raspberry Pi"""
    
    def __init__(self):
        self.history = {
            'cpu': deque(maxlen=60),
            'memory': deque(maxlen=60),
            'network': deque(maxlen=60),
            'connections': deque(maxlen=60)
        }
        
    def collect_metrics(self):
        """Collect current system metrics"""
        metrics = {
            'timestamp': time.time(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
            'network_connections': len(psutil.net_connections()),
            'network_io': psutil.net_io_counters()._asdict(),
            'load_average': psutil.getloadavg() if hasattr(psutil, 'getloadavg') else (0, 0, 0)
        }
        
        # Store in history
        self.history['cpu'].append(metrics['cpu_percent'])
        self.history['memory'].append(metrics['memory_percent'])
        self.history['connections'].append(metrics['network_connections'])
        
        return metrics
    
    def check_anomalies(self):
        """Check for system metric anomalies"""
        alerts = []
        
        # Check CPU
        if len(self.history['cpu']) > 10:
            avg_cpu = sum(self.history['cpu']) / len(self.history['cpu'])
            if avg_cpu > 90:
                alerts.append({
                    'type': 'high_cpu',
                    'severity': 'medium',
                    'value': avg_cpu,
                    'message': f'High CPU usage detected: {avg_cpu:.1f}%'
                })
                
        # Check memory
        if len(self.history['memory']) > 10:
            avg_mem = sum(self.history['memory']) / len(self.history['memory'])
            if avg_mem > 90:
                alerts.append({
                    'type': 'high_memory',
                    'severity': 'medium',
                    'value': avg_mem,
                    'message': f'High memory usage detected: {avg_mem:.1f}%'
                })
                
        # Check connection count
        if len(self.history['connections']) > 10:
            avg_conn = sum(self.history['connections']) / len(self.history['connections'])
            current_conn = self.history['connections'][-1]
            
            # Alert if connections spike significantly
            if current_conn > avg_conn * 3 and current_conn > 50:
                alerts.append({
                    'type': 'connection_spike',
                    'severity': 'high',
                    'value': current_conn,
                    'message': f'Connection spike detected: {current_conn} active connections (avg: {avg_conn:.0f})'
                })
                
        return alerts


class DDoSDetector:
    """Detect DDoS attack patterns"""
    
    def __init__(self):
        self.packet_counts = defaultdict(lambda: deque(maxlen=100))
        self.time_window = 10  # seconds
        self.threshold = 1000  # packets per time window
        
    def add_packet(self, src_ip, timestamp=None):
        """Record a packet"""
        if timestamp is None:
            timestamp = time.time()
            
        self.packet_counts[src_ip].append(timestamp)
        
    def check_ddos(self):
        """Check for DDoS patterns"""
        alerts = []
        current_time = time.time()
        
        for src_ip, timestamps in self.packet_counts.items():
            # Count packets in time window
            recent_packets = [t for t in timestamps if current_time - t < self.time_window]
            
            if len(recent_packets) >= self.threshold:
                alerts.append({
                    'type': 'ddos_attack',
                    'severity': 'critical',
                    'source_ip': src_ip,
                    'packet_rate': len(recent_packets) / self.time_window,
                    'message': f'Possible DDoS attack from {src_ip}: {len(recent_packets)} packets in {self.time_window}s'
                })
                
        return alerts
