"""
Feature Extractor for Network Traffic
Converts raw packet data into features matching the training dataset format
"""

import numpy as np
from collections import defaultdict
import time

class FlowFeatureExtractor:
    """Extract features from network flows for anomaly detection"""
    
    def __init__(self):
        self.flows = defaultdict(lambda: {
            'packets': [],
            'timestamps': [],
            'fwd_packets': [],
            'bwd_packets': [],
            'flags': defaultdict(int),
            'start_time': None,
            'last_time': None
        })
        self.flow_timeout = 120  # seconds
        
    def get_flow_key(self, packet_info):
        """Create a unique key for each flow (5-tuple)"""
        src_ip = packet_info.get('src_ip', '')
        dst_ip = packet_info.get('dst_ip', '')
        src_port = packet_info.get('src_port', 0)
        dst_port = packet_info.get('dst_port', 0)
        protocol = packet_info.get('protocol', '')
        
        # Normalize flow direction
        if src_ip < dst_ip:
            return f"{src_ip}:{src_port}-{dst_ip}:{dst_port}-{protocol}"
        else:
            return f"{dst_ip}:{dst_port}-{src_ip}:{src_port}-{protocol}"
    
    def add_packet(self, packet_info):
        """Add a packet to its corresponding flow"""
        flow_key = self.get_flow_key(packet_info)
        flow = self.flows[flow_key]
        
        timestamp = packet_info.get('timestamp', time.time())
        packet_len = packet_info.get('length', 0)
        flags = packet_info.get('flags', {})
        direction = packet_info.get('direction', 'fwd')  # fwd or bwd
        header_len = packet_info.get('header_length', 0)
        
        # Initialize flow if new
        if flow['start_time'] is None:
            flow['start_time'] = timestamp
            
        flow['last_time'] = timestamp
        flow['timestamps'].append(timestamp)
        flow['packets'].append(packet_len)
        
        # Track direction
        if direction == 'fwd':
            flow['fwd_packets'].append({'len': packet_len, 'header': header_len})
        else:
            flow['bwd_packets'].append({'len': packet_len, 'header': header_len})
            
        # Track TCP flags
        for flag, value in flags.items():
            if value:
                flow['flags'][flag] += 1
                
    def extract_features(self, flow_key):
        """Extract features from a flow"""
        flow = self.flows[flow_key]
        
        if not flow['packets']:
            return None
            
        # Calculate basic statistics
        fwd_packets = flow['fwd_packets']
        bwd_packets = flow['bwd_packets']
        timestamps = flow['timestamps']
        
        total_fwd = len(fwd_packets)
        total_bwd = len(bwd_packets)
        
        if total_fwd == 0 and total_bwd == 0:
            return None
            
        # Flow duration
        duration = (flow['last_time'] - flow['start_time']) if flow['start_time'] else 0
        duration = max(duration, 0.000001)  # Avoid division by zero
        
        # Packet lengths
        fwd_lengths = [p['len'] for p in fwd_packets] if fwd_packets else [0]
        bwd_lengths = [p['len'] for p in bwd_packets] if bwd_packets else [0]
        all_lengths = flow['packets']
        
        # Header lengths
        fwd_header_lengths = [p['header'] for p in fwd_packets] if fwd_packets else [0]
        bwd_header_lengths = [p['header'] for p in bwd_packets] if bwd_packets else [0]
        
        # Inter-arrival times
        iats = []
        fwd_iats = []
        bwd_iats = []
        
        if len(timestamps) > 1:
            iats = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
            
        # Calculate features matching training dataset
        features = {
            'flow_duration': duration * 1000000,  # Convert to microseconds
            'total_fwd_packets': total_fwd,
            'total_bwd_packets': total_bwd,
            'total_length_fwd_packets': sum(fwd_lengths),
            'total_length_bwd_packets': sum(bwd_lengths),
            'fwd_packet_length_max': max(fwd_lengths),
            'fwd_packet_length_min': min(fwd_lengths),
            'fwd_packet_length_mean': np.mean(fwd_lengths),
            'bwd_packet_length_max': max(bwd_lengths),
            'bwd_packet_length_min': min(bwd_lengths),
            'bwd_packet_length_mean': np.mean(bwd_lengths),
            'flow_bytes_per_sec': sum(all_lengths) / duration if duration > 0 else 0,
            'flow_packets_per_sec': len(all_lengths) / duration if duration > 0 else 0,
            'flow_iat_mean': np.mean(iats) if iats else 0,
            'flow_iat_std': np.std(iats) if iats else 0,
            'fwd_iat_total': sum(fwd_iats) if fwd_iats else 0,
            'fwd_iat_mean': np.mean(fwd_iats) if fwd_iats else 0,
            'bwd_iat_total': sum(bwd_iats) if bwd_iats else 0,
            'bwd_iat_mean': np.mean(bwd_iats) if bwd_iats else 0,
            'psh_flag_count': flow['flags'].get('PSH', 0),
            'syn_flag_count': flow['flags'].get('SYN', 0),
            'rst_flag_count': flow['flags'].get('RST', 0),
            'ack_flag_count': flow['flags'].get('ACK', 0),
            'urg_flag_count': flow['flags'].get('URG', 0),
            'down_up_ratio': total_bwd / total_fwd if total_fwd > 0 else 0,
            'avg_packet_size': np.mean(all_lengths),
            'fwd_header_length': sum(fwd_header_lengths),
            'bwd_header_length': sum(bwd_header_lengths),
        }
        
        return features
    
    def get_all_features(self):
        """Extract features from all active flows"""
        current_time = time.time()
        features_list = []
        
        # Clean up old flows and extract features
        flows_to_remove = []
        
        for flow_key, flow in self.flows.items():
            # Extract features for current state of flow
            features = self.extract_features(flow_key)
            if features:
                # Convert to list array format so it's easier to serialize/use
                features_list.append(self.features_to_array(features).tolist())
                
            # Remove timed-out flows
            if flow['last_time'] and (current_time - flow['last_time']) > self.flow_timeout:
                flows_to_remove.append(flow_key)
                
        # Remove old flows
        for flow_key in flows_to_remove:
            del self.flows[flow_key]
            
        return features_list
    
    def features_to_array(self, features_dict):
        """Convert feature dictionary to numpy array in correct order"""
        feature_order = [
            'flow_duration', 'total_fwd_packets', 'total_bwd_packets',
            'total_length_fwd_packets', 'total_length_bwd_packets',
            'fwd_packet_length_max', 'fwd_packet_length_min', 'fwd_packet_length_mean',
            'bwd_packet_length_max', 'bwd_packet_length_min', 'bwd_packet_length_mean',
            'flow_bytes_per_sec', 'flow_packets_per_sec',
            'flow_iat_mean', 'flow_iat_std',
            'fwd_iat_total', 'fwd_iat_mean',
            'bwd_iat_total', 'bwd_iat_mean',
            'psh_flag_count', 'syn_flag_count', 'rst_flag_count', 'ack_flag_count', 'urg_flag_count',
            'down_up_ratio', 'avg_packet_size',
            'fwd_header_length', 'bwd_header_length'
        ]
        
        return np.array([features_dict.get(f, 0) for f in feature_order])
