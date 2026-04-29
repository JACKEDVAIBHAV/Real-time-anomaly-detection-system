"""
Generate Research Paper Visualizations
Creates professional diagrams and charts for academic publication
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import numpy as np

# Set professional style
plt.style.use('seaborn-v0_8-paper')
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 10

def create_attack_detection_flowchart():
    """Create attack detection workflow flowchart"""
    fig, ax = plt.subplots(figsize=(10, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis('off')
    
    # Define positions and boxes
    boxes = [
        (5, 13, "Network Traffic\nCapture", '#4A90E2'),
        (5, 11.5, "Packet Analysis", '#50C878'),
        (5, 10, "Feature Extraction\n(28 Features)", '#FF8C42'),
        (2.5, 8, "Rule-based\nDetection?", '#FFD700', 'diamond'),
        (7.5, 8, "Immediate\nAlert", '#E74C3C'),
        (5, 6.5, "ML Model\nInference", '#9B59B6'),
        (5, 5, "Score >\nThreshold?", '#FFD700', 'diamond'),
        (7.5, 5, "ML Anomaly\nAlert", '#E74C3C'),
        (2.5, 5, "Normal\nTraffic", '#27AE60'),
        (5, 3.5, "Alert Manager", '#F39C12'),
        (5, 2, "Dashboard\nNotification", '#3498DB'),
    ]
    
    # Draw boxes
    for i, box in enumerate(boxes):
        x, y, text, color = box[:4]
        shape = box[4] if len(box) > 4 else 'rect'
        
        if shape == 'diamond':
            # Diamond shape for decisions
            diamond = mpatches.FancyBboxPatch((x-0.6, y-0.4), 1.2, 0.8,
                                             boxstyle="round,pad=0.1",
                                             edgecolor='black', facecolor=color,
                                             linewidth=2, transform=ax.transData)
            ax.add_patch(diamond)
        else:
            # Rectangle for processes
            rect = FancyBboxPatch((x-0.8, y-0.3), 1.6, 0.6,
                                 boxstyle="round,pad=0.05",
                                 edgecolor='black', facecolor=color,
                                 linewidth=1.5)
            ax.add_patch(rect)
        
        ax.text(x, y, text, ha='center', va='center', fontsize=9,
               fontweight='bold', color='white')
    
    # Draw arrows
    arrows = [
        (5, 12.7, 5, 11.8),
        (5, 11.2, 5, 10.3),
        (5, 9.7, 5, 8.4),
        (2.5, 7.6, 2.5, 5.4),  # Rule-based to Normal
        (2.8, 8, 7.2, 8),  # Rule-based to Alert
        (5, 6.2, 5, 5.4),
        (5.3, 5, 7.2, 5),  # Threshold to ML Alert
        (4.7, 5, 2.8, 5),  # Threshold to Normal
        (7.5, 7.7, 7.5, 3.8),  # Immediate alert to Alert Manager
        (7.5, 4.7, 5.3, 3.8),  # ML alert to Alert Manager
        (5, 3.2, 5, 2.3),
    ]
    
    for x1, y1, x2, y2 in arrows:
        arrow = FancyArrowPatch((x1, y1), (x2, y2),
                               arrowstyle='->', mutation_scale=20,
                               linewidth=2, color='#2C3E50')
        ax.add_patch(arrow)
    
    # Add labels
    ax.text(5.5, 8.3, 'YES', fontsize=8, color='red')
    ax.text(3.5, 7.5, 'NO', fontsize=8, color='green')
    ax.text(6, 5.3, 'YES', fontsize=8, color='red')
    ax.text(3.5, 4.7, 'NO', fontsize=8, color='green')
    
    plt.title('Attack Detection Workflow', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('attack_detection_flowchart.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Created attack_detection_flowchart.png")
    plt.close()

def create_performance_metrics():
    """Create performance metrics visualization"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
    
    # 1. Detection Latency Gauge
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis('off')
    
    # Draw gauge
    theta = np.linspace(0, np.pi, 100)
    r = 4
    x_arc = 5 + r * np.cos(theta)
    y_arc = 2 + r * np.sin(theta)
    
    # Color zones
    ax1.fill_between(x_arc[:33], y_arc[:33], 2, color='#27AE60', alpha=0.3)
    ax1.fill_between(x_arc[33:66], y_arc[33:66], 2, color='#F39C12', alpha=0.3)
    ax1.fill_between(x_arc[66:], y_arc[66:], 2, color='#E74C3C', alpha=0.3)
    
    # Needle (pointing to 1.8 seconds)
    needle_angle = np.pi * 0.82
    needle_x = [5, 5 + 3.5 * np.cos(needle_angle)]
    needle_y = [2, 2 + 3.5 * np.sin(needle_angle)]
    ax1.plot(needle_x, needle_y, 'k-', linewidth=3)
    ax1.plot(5, 2, 'ko', markersize=10)
    
    ax1.text(5, 7, 'Detection Latency', ha='center', fontsize=12, fontweight='bold')
    ax1.text(5, 0.5, '1.8 seconds', ha='center', fontsize=14, fontweight='bold', color='#27AE60')
    ax1.text(1.5, 2, '0s', fontsize=9)
    ax1.text(8.5, 2, '5s', fontsize=9)
    
    # 2. CPU Usage Bar
    categories = ['Current', 'Target', 'Maximum']
    values = [15, 20, 100]
    colors = ['#27AE60', '#3498DB', '#E74C3C']
    
    bars = ax2.barh(categories, values, color=colors, alpha=0.7)
    ax2.set_xlabel('CPU Usage (%)', fontsize=10)
    ax2.set_title('CPU Usage (Raspberry Pi)', fontsize=12, fontweight='bold')
    ax2.set_xlim(0, 110)
    
    for i, (bar, val) in enumerate(zip(bars, values)):
        ax2.text(val + 2, i, f'{val}%', va='center', fontweight='bold')
    
    # 3. Detection Accuracy
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.axis('off')
    
    # Draw circular progress
    circle_bg = Circle((5, 5), 3, color='#ECF0F1', zorder=1)
    ax3.add_patch(circle_bg)
    
    # Progress arc (96%)
    theta_progress = np.linspace(0, 2 * np.pi * 0.96, 100)
    x_progress = 5 + 3.2 * np.cos(theta_progress - np.pi/2)
    y_progress = 5 + 3.2 * np.sin(theta_progress - np.pi/2)
    ax3.plot(x_progress, y_progress, color='#27AE60', linewidth=15)
    
    ax3.text(5, 5, '96%', ha='center', va='center', fontsize=24, fontweight='bold', color='#27AE60')
    ax3.text(5, 2, 'Detection Accuracy', ha='center', fontsize=11, fontweight='bold')
    ax3.text(5, 1.2, '(True Positive Rate)', ha='center', fontsize=9, style='italic')
    
    # 4. Network Overhead Speedometer
    ax4.set_xlim(0, 10)
    ax4.set_ylim(0, 10)
    ax4.axis('off')
    
    # Draw speedometer arc
    theta_speed = np.linspace(0, np.pi, 100)
    x_speed = 5 + 4 * np.cos(theta_speed)
    y_speed = 2 + 4 * np.sin(theta_speed)
    
    # Color zones for network overhead
    ax4.fill_between(x_speed[:50], y_speed[:50], 2, color='#27AE60', alpha=0.3)
    ax4.fill_between(x_speed[50:75], y_speed[50:75], 2, color='#F39C12', alpha=0.3)
    ax4.fill_between(x_speed[75:], y_speed[75:], 2, color='#E74C3C', alpha=0.3)
    
    # Needle (0.5 Mbps)
    needle_angle_speed = np.pi * 0.9
    needle_x_speed = [5, 5 + 3.5 * np.cos(needle_angle_speed)]
    needle_y_speed = [2, 2 + 3.5 * np.sin(needle_angle_speed)]
    ax4.plot(needle_x_speed, needle_y_speed, 'k-', linewidth=3)
    ax4.plot(5, 2, 'ko', markersize=10)
    
    ax4.text(5, 7, 'Network Overhead', ha='center', fontsize=12, fontweight='bold')
    ax4.text(5, 0.5, '0.5 Mbps', ha='center', fontsize=14, fontweight='bold', color='#27AE60')
    ax4.text(1, 2, '0', fontsize=9)
    ax4.text(9, 2, '5 Mbps', fontsize=9)
    
    plt.suptitle('System Performance Metrics', fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('performance_metrics.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Created performance_metrics.png")
    plt.close()

def create_federated_learning_diagram():
    """Create federated learning integration diagram"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Training Phase
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis('off')
    ax1.text(5, 5.5, 'Training Phase (Offline)', ha='center', fontsize=14, fontweight='bold')
    
    # Client nodes
    client_positions = [(2, 3), (4, 3), (6, 3), (8, 3)]
    for i, (x, y) in enumerate(client_positions):
        circle = Circle((x, y), 0.4, color='#3498DB', alpha=0.7)
        ax1.add_patch(circle)
        ax1.text(x, y, f'C{i+1}', ha='center', va='center', color='white', fontweight='bold')
        ax1.text(x, y-0.8, 'Local\nData', ha='center', fontsize=8)
        
        # Arrows to server
        arrow = FancyArrowPatch((x, y-0.5), (5, 1.5),
                               arrowstyle='->', mutation_scale=15,
                               linewidth=2, color='#2C3E50')
        ax1.add_patch(arrow)
    
    # Server
    server_rect = FancyBboxPatch((4, 0.5), 2, 1,
                                boxstyle="round,pad=0.1",
                                edgecolor='black', facecolor='#27AE60',
                                linewidth=2)
    ax1.add_patch(server_rect)
    ax1.text(5, 1, 'Aggregation\nServer', ha='center', va='center',
            color='white', fontweight='bold', fontsize=10)
    
    # Clustering indication
    ax1.plot([1.5, 4.5], [4, 4], 'b--', linewidth=2, alpha=0.5)
    ax1.plot([5.5, 8.5], [4, 4], 'r--', linewidth=2, alpha=0.5)
    ax1.text(3, 4.3, 'Cluster 1', ha='center', fontsize=9, color='blue')
    ax1.text(7, 4.3, 'Cluster 2', ha='center', fontsize=9, color='red')
    
    # Inference Phase
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis('off')
    ax2.text(5, 5.5, 'Inference Phase (Real-time)', ha='center', fontsize=14, fontweight='bold')
    
    # Raspberry Pi
    rpi_rect = FancyBboxPatch((0.5, 2), 1.5, 1,
                             boxstyle="round,pad=0.1",
                             edgecolor='black', facecolor='#E74C3C',
                             linewidth=2)
    ax2.add_patch(rpi_rect)
    ax2.text(1.25, 2.5, 'Raspberry\nPi', ha='center', va='center',
            color='white', fontweight='bold', fontsize=9)
    
    # Trained Model
    model_rect = FancyBboxPatch((3.5, 2), 3, 1,
                               boxstyle="round,pad=0.1",
                               edgecolor='black', facecolor='#9B59B6',
                               linewidth=2)
    ax2.add_patch(model_rect)
    ax2.text(5, 2.5, 'Trained ML Model\n(Neural Network)', ha='center', va='center',
            color='white', fontweight='bold', fontsize=9)
    
    # Dashboard
    dash_rect = FancyBboxPatch((8, 2), 1.5, 1,
                              boxstyle="round,pad=0.1",
                              edgecolor='black', facecolor='#F39C12',
                              linewidth=2)
    ax2.add_patch(dash_rect)
    ax2.text(8.75, 2.5, 'Real-time\nDashboard', ha='center', va='center',
            color='white', fontweight='bold', fontsize=9)
    
    # Arrows
    arrow1 = FancyArrowPatch((2, 2.5), (3.5, 2.5),
                            arrowstyle='->', mutation_scale=20,
                            linewidth=2.5, color='#2C3E50')
    ax2.add_patch(arrow1)
    ax2.text(2.75, 3, 'Traffic', ha='center', fontsize=8)
    
    arrow2 = FancyArrowPatch((6.5, 2.5), (8, 2.5),
                            arrowstyle='->', mutation_scale=20,
                            linewidth=2.5, color='#2C3E50')
    ax2.add_patch(arrow2)
    ax2.text(7.25, 3, 'Alerts', ha='center', fontsize=8)
    
    # Deployment arrow between phases
    fig.text(0.5, 0.5, '⬇ Model Deployment ⬇', ha='center', fontsize=12,
            fontweight='bold', color='#E74C3C')
    
    plt.suptitle('Federated Learning Integration with Real-time Detection',
                fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('federated_learning_integration.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Created federated_learning_integration.png")
    plt.close()

def create_comparison_chart():
    """Create comparison chart of detection methods"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    methods = ['Rule-based\nSSH Monitor', 'Rule-based\nPort Scan', 'Rule-based\nDDoS', 'ML-based\nAnomaly']
    accuracy = [95, 88, 92, 96]
    latency = [0.5, 0.3, 0.4, 1.8]
    false_positive = [2, 8, 5, 4]
    
    x = np.arange(len(methods))
    width = 0.25
    
    bars1 = ax.bar(x - width, accuracy, width, label='Accuracy (%)', color='#27AE60', alpha=0.8)
    bars2 = ax.bar(x, latency, width, label='Latency (s)', color='#3498DB', alpha=0.8)
    bars3 = ax.bar(x + width, false_positive, width, label='False Positive (%)', color='#E74C3C', alpha=0.8)
    
    ax.set_xlabel('Detection Method', fontsize=12, fontweight='bold')
    ax.set_ylabel('Value', fontsize=12, fontweight='bold')
    ax.set_title('Comparison of Detection Methods', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(methods)
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}',
                   ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    plt.savefig('detection_comparison.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ Created detection_comparison.png")
    plt.close()

if __name__ == '__main__':
    print("Generating research paper visualizations...")
    print()
    
    create_attack_detection_flowchart()
    create_performance_metrics()
    create_federated_learning_diagram()
    create_comparison_chart()
    
    print()
    print("✓ All visualizations created successfully!")
    print()
    print("Generated files:")
    print("  - attack_detection_flowchart.png")
    print("  - performance_metrics.png")
    print("  - federated_learning_integration.png")
    print("  - detection_comparison.png")
