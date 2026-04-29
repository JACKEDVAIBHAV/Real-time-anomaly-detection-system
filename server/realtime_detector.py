"""
Real-Time Anomaly Detector
Uses trained ML models to detect anomalies in network traffic
"""

import sys
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_ROOT, 'ml'))  # for models, feature_extractor

import torch
import numpy as np
import logging
from models import SimpleDNN
import pickle
import os

logger = logging.getLogger('RealtimeDetector')


class RealtimeDetector:
    """Real-time anomaly detection using trained models"""
    
    def __init__(self, model_path=None, threshold=0.7):
        self.threshold = threshold
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.scaler = None
        self.feature_stats = None
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            logger.warning("No model loaded. Will use rule-based detection only.")
            
    def load_model(self, model_path):
        """Load trained model"""
        try:
            logger.info(f"Loading model from {model_path}")
            
            # Try to load model checkpoint
            checkpoint = torch.load(model_path, map_location=self.device)
            
            if isinstance(checkpoint, dict):
                # Model saved with state dict
                input_dim = checkpoint.get('input_dim', 28)  # Default from feature extractor
                self.model = SimpleDNN(input_dim)
                self.model.load_state_dict(checkpoint.get('model_state_dict', checkpoint))
                
                # Load scaler if available
                if 'scaler' in checkpoint:
                    self.scaler = checkpoint['scaler']
                if 'feature_stats' in checkpoint:
                    self.feature_stats = checkpoint['feature_stats']
            else:
                # Direct state dict
                input_dim = 28
                self.model = SimpleDNN(input_dim)
                self.model.load_state_dict(checkpoint)
                
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None
            
    def normalize_features(self, features):
        """Normalize features using training statistics"""
        if self.scaler is not None:
            return self.scaler.transform(features)
        elif self.feature_stats is not None:
            # Manual normalization
            mean = self.feature_stats['mean']
            std = self.feature_stats['std']
            return (features - mean) / (std + 1e-8)
        else:
            # Simple min-max normalization
            return (features - np.min(features)) / (np.max(features) - np.min(features) + 1e-8)
            
    def predict(self, features):
        """Predict anomaly score for features"""
        if self.model is None:
            return None
            
        try:
            # Convert to numpy array if needed
            if isinstance(features, list):
                features = np.array(features)
                
            # Reshape if needed
            if len(features.shape) == 1:
                features = features.reshape(1, -1)
                
            # Normalize
            features = self.normalize_features(features)
            
            # Convert to tensor
            features_tensor = torch.FloatTensor(features).to(self.device)
            
            # Predict
            with torch.no_grad():
                output = self.model(features_tensor)
                scores = output.cpu().numpy().flatten()
                
            return scores
            
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            return None
            
    def detect_anomalies(self, flow_features):
        """Detect anomalies in flow features"""
        alerts = []
        
        if not flow_features:
            return alerts
            
        try:
            # Convert features to array
            from feature_extractor import FlowFeatureExtractor
            extractor = FlowFeatureExtractor()
            
            feature_arrays = []
            for features_dict in flow_features:
                feature_array = extractor.features_to_array(features_dict)
                feature_arrays.append(feature_array)
                
            if not feature_arrays:
                return alerts
                
            features_matrix = np.array(feature_arrays)
            
            # Get predictions
            scores = self.predict(features_matrix)
            
            if scores is not None:
                # Check for anomalies
                for i, score in enumerate(scores):
                    if score > self.threshold:
                        alert = {
                            'type': 'ml_anomaly',
                            'severity': 'high' if score > 0.9 else 'medium',
                            'score': float(score),
                            'features': flow_features[i],
                            'message': f'ML model detected anomaly (score: {score:.3f})'
                        }
                        alerts.append(alert)
                        
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            
        return alerts
        
    def batch_predict(self, features_list):
        """Predict on batch of features"""
        if not features_list:
            return []
            
        try:
            features_matrix = np.array(features_list)
            scores = self.predict(features_matrix)
            return scores if scores is not None else []
        except Exception as e:
            logger.error(f"Error in batch prediction: {e}")
            return []
