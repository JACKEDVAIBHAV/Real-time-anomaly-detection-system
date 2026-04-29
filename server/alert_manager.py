"""
Alert Manager - Handle and distribute security alerts
"""

import logging
import json
import time
from datetime import datetime
from collections import deque
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger('AlertManager')


class AlertManager:
    """Manage security alerts and notifications"""
    
    def __init__(self, config):
        self.config = config
        self.alert_history = deque(maxlen=1000)
        self.alert_counts = {
            'ssh_brute_force': 0,
            'port_scan': 0,
            'ddos_attack': 0,
            'high_cpu': 0,
            'high_memory': 0,
            'connection_spike': 0,
            'ml_anomaly': 0
        }
        
        # Email settings
        self.email_enabled = config.get('alerts', {}).get('enable_email', False)
        self.console_enabled = config.get('alerts', {}).get('enable_console', True)
        
    def process_alert(self, alert):
        """Process and distribute an alert"""
        # Add timestamp if not present
        if 'timestamp' not in alert:
            alert['timestamp'] = time.time()
            
        # Add to history
        self.alert_history.append(alert)
        
        # Update counts
        alert_type = alert.get('type', 'unknown')
        if alert_type in self.alert_counts:
            self.alert_counts[alert_type] += 1
            
        # Console output
        if self.console_enabled:
            self._log_to_console(alert)
            
        # Email notification
        if self.email_enabled:
            self._send_email(alert)
            
        return alert
        
    def _log_to_console(self, alert):
        """Log alert to console"""
        severity = alert.get('severity', 'info').upper()
        alert_type = alert.get('type', 'unknown')
        message = alert.get('message', 'No message')
        
        timestamp = datetime.fromtimestamp(alert['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        
        log_msg = f"[{timestamp}] [{severity}] {alert_type}: {message}"
        
        if severity == 'CRITICAL':
            logger.critical(log_msg)
        elif severity == 'HIGH':
            logger.error(log_msg)
        elif severity == 'MEDIUM':
            logger.warning(log_msg)
        else:
            logger.info(log_msg)
            
    def _send_email(self, alert):
        """Send email notification for alert"""
        try:
            email_config = self.config.get('alerts', {})
            
            msg = MIMEMultipart()
            msg['From'] = email_config.get('email_from')
            msg['To'] = email_config.get('email_to')
            msg['Subject'] = f"Security Alert: {alert.get('type', 'Unknown')}"
            
            # Create email body
            body = f"""
Security Alert Detected

Type: {alert.get('type', 'Unknown')}
Severity: {alert.get('severity', 'Unknown')}
Time: {datetime.fromtimestamp(alert['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}

Message: {alert.get('message', 'No message')}

Details:
{json.dumps(alert, indent=2)}

---
Raspberry Pi Security Monitoring System
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(email_config.get('smtp_server'), email_config.get('smtp_port'))
            server.starttls()
            # Note: Add authentication if needed
            # server.login(username, password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email alert sent for {alert.get('type')}")
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            
    def get_recent_alerts(self, count=50):
        """Get recent alerts"""
        return list(self.alert_history)[-count:]
        
    def get_alert_stats(self):
        """Get alert statistics"""
        return {
            'total_alerts': len(self.alert_history),
            'by_type': dict(self.alert_counts),
            'recent_count': len([a for a in self.alert_history if time.time() - a['timestamp'] < 3600])
        }
        
    def clear_history(self):
        """Clear alert history"""
        self.alert_history.clear()
        for key in self.alert_counts:
            self.alert_counts[key] = 0
