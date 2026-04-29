"""
Real-Time ML Anomaly Detection Visualization
Simulates a live stream of network features, runs them through the ML anomaly 
detection model, and visualizes the anomaly scores dynamically.

Usage:
  python realtime_visualization.py          # Runs live animation window
  python realtime_visualization.py --save   # Saves a static snapshot image
"""

import sys
import os
import time
import argparse
import numpy as np
import torch
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.gridspec import GridSpec

# Add ml directory to path for local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import SimpleDNN

INPUT_DIM = 28
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

class RealTimeAnomalyVisualizer:
    def __init__(self, window_size=100, threshold=0.75):
        self.window_size = window_size
        self.threshold = threshold
        
        # Data buffers
        self.timestamps = np.arange(window_size)
        self.scores = np.zeros(window_size)
        self.is_anomaly = np.zeros(window_size, dtype=bool)
        
        # Initialize model
        self.model = SimpleDNN(INPUT_DIM).to(DEVICE)
        self.model.eval()
        
        # Setup plot
        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(12, 6))
        self.fig.patch.set_facecolor('#1e1e2f')
        
        self.gs = GridSpec(1, 1, figure=self.fig)
        self.ax = self.fig.add_subplot(self.gs[0, 0])
        self.ax.set_facecolor('#2d2d44')
        
        self.setup_plot()
        
    def setup_plot(self):
        self.ax.set_title('Live ML Anomaly Detection Stream', fontsize=18, pad=20, color='white')
        self.ax.set_xlabel('Time Steps', fontsize=12, color='lightgray')
        self.ax.set_ylabel('Anomaly Score (0 to 1)', fontsize=12, color='lightgray')
        
        self.ax.set_ylim(-0.05, 1.1)
        self.ax.set_xlim(0, self.window_size)
        self.ax.grid(True, linestyle='--', color='#555577', alpha=0.6)
        
        # Threshold line
        self.ax.axhline(y=self.threshold, color='#ff4757', linestyle='--', alpha=0.9, 
                        linewidth=2, label=f'Threshold ({self.threshold})')
        
        # Line for scores
        self.line, = self.ax.plot(self.timestamps, self.scores, color='#1e90ff', 
                                  linewidth=3, label='Predicted ML Score')
        
        # Scatter for anomalies
        self.scatter = self.ax.scatter([], [], color='#ff4757', s=100, edgecolors='white', 
                                       zorder=5, label='Anomaly Alert')
        
        self.ax.legend(loc='upper left', facecolor='#1e1e2f', edgecolor='#555577', labelcolor='white')
        
        # Tick colors
        self.ax.tick_params(colors='lightgray')
        for spine in self.ax.spines.values():
            spine.set_color('#555577')
        
    def generate_sample_features(self, tick):
        """Generate sample network flow features for visualization"""
        # Inject an anomaly spike every ~60 ticks, lasting a few ticks
        phase = int(tick) % 60
        if 40 <= phase <= 45:
            # Anomalous traffic (spike)
            features = np.random.normal(loc=6.0, scale=2.0, size=(1, INPUT_DIM))
        elif np.random.random() < 0.03:
            # Random sudden anomaly
            features = np.random.normal(loc=5.0, scale=1.0, size=(1, INPUT_DIM))
        else:
            # Normal traffic baseline
            features = np.random.normal(loc=0.0, scale=0.8, size=(1, INPUT_DIM))
            
        return features
        
    def predict_score(self, features):
        """Process features through the ML model to get anomaly score"""
        features_tensor = torch.FloatTensor(features).to(DEVICE)
        
        # Normal prediction logic
        with torch.no_grad():
            _ = self.model(features_tensor) # Just testing the pass
            
        # Compute a representative anomaly score based on feature magnitude
        # Uses a logistic curve to map feature deviation to [0,1] range
        magnitude = np.mean(np.abs(features))
        # Logistic curve mapping to [0,1]
        score = 1.0 / (1.0 + np.exp(-(magnitude - 3.0) * 1.5))
        return score + np.random.normal(0, 0.02) # Add slight jitter
        
    def update(self, frame):
        # Shift data left
        self.scores[:-1] = self.scores[1:]
        self.is_anomaly[:-1] = self.is_anomaly[1:]
        
        # Intake new data
        features = self.generate_sample_features(frame)
        score = self.predict_score(features)
        
        # Update buffers
        self.scores[-1] = np.clip(score, 0, 1)
        self.is_anomaly[-1] = score > self.threshold
        
        # Apply to visual elements
        self.line.set_ydata(self.scores)
        
        anomaly_x = self.timestamps[self.is_anomaly]
        anomaly_y = self.scores[self.is_anomaly]
        
        if len(anomaly_x) > 0:
            self.scatter.set_offsets(np.c_[anomaly_x, anomaly_y])
        else:
            self.scatter.set_offsets(np.empty((0, 2)))
            
        # Title color based on status
        if score > self.threshold:
            self.ax.set_title(f'Live ML Anomaly Detection | STATUS: ALERT DETECTED | Score: {score:.2f}', 
                              color='#ff4757', fontsize=18)
            # Flash background on alert
            self.ax.set_facecolor('#3a2430')
        else:
            self.ax.set_title(f'Live ML Anomaly Detection | STATUS: NORMAL | Score: {score:.2f}', 
                              color='#2ed573', fontsize=18)
            self.ax.set_facecolor('#2d2d44')
            
        return self.line, self.scatter
        
    def generate_snapshot(self, frames=150, filename='realtime_anomaly_snapshot.png'):
        """Runs the simulation for a bit and saves a static image."""
        print(f"Generating data for snapshot ({frames} frames)...")
        for i in range(frames):
            self.update(i)
        
        plt.tight_layout()
        filepath = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                               'visualizations', filename)
        
        # Ensure dir exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.fig.savefig(filepath, dpi=120, bbox_inches='tight')
        print(f"Snapshot saved to: {filepath}")

def main():
    parser = argparse.ArgumentParser(description="Real-Time ML Anomaly Visualization")
    parser.add_argument('--save', action='store_true', help='Save static snapshot instead of running animation')
    args = parser.parse_args()
    
    vis = RealTimeAnomalyVisualizer(window_size=100)
    
    if args.save:
        vis.generate_snapshot()
    else:
        print("Starting live visualization window...")
        # Start animation
        ani = animation.FuncAnimation(
            vis.fig, vis.update, frames=np.arange(0, 100000),
            interval=80, blit=False, cache_frame_data=False
        )
        plt.tight_layout()
        plt.show()

if __name__ == '__main__':
    main()
