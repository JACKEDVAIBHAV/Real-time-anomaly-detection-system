"""
Feature Extraction Visualization for Research Paper
Generates publication-quality Matplotlib figures showing how the Raspberry Pi
extracts 28 network flow features for real-time anomaly detection.

Outputs saved to: visualizations/
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.gridspec import GridSpec
import numpy as np
import os

# Output directory
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(OUT_DIR, exist_ok=True)

# === 28 Features grouped by category ===
FEATURE_CATEGORIES = {
    'Flow-Level\nStatistics': {
        'color': '#4f8cff',
        'features': ['flow_duration', 'flow_bytes/s', 'flow_packets/s', 'down_up_ratio', 'avg_packet_size'],
        'indices': [1, 12, 13, 25, 26]
    },
    'Packet Count\nFeatures': {
        'color': '#2ed573',
        'features': ['total_fwd_packets', 'total_bwd_packets'],
        'indices': [2, 3]
    },
    'Packet Size\nFeatures': {
        'color': '#ffa502',
        'features': ['total_len_fwd_pkts', 'total_len_bwd_pkts',
                     'fwd_pkt_len_max', 'fwd_pkt_len_min', 'fwd_pkt_len_mean',
                     'bwd_pkt_len_max', 'bwd_pkt_len_min', 'bwd_pkt_len_mean'],
        'indices': [4, 5, 6, 7, 8, 9, 10, 11]
    },
    'Inter-Arrival\nTime (IAT)': {
        'color': '#a855f7',
        'features': ['flow_iat_mean', 'flow_iat_std',
                     'fwd_iat_total', 'fwd_iat_mean',
                     'bwd_iat_total', 'bwd_iat_mean'],
        'indices': [14, 15, 16, 17, 18, 19]
    },
    'TCP Flag\nCounters': {
        'color': '#ff4757',
        'features': ['psh_flag_count', 'syn_flag_count', 'rst_flag_count',
                     'ack_flag_count', 'urg_flag_count'],
        'indices': [20, 21, 22, 23, 24]
    },
    'Header Length\nFeatures': {
        'color': '#00d4ff',
        'features': ['fwd_header_length', 'bwd_header_length'],
        'indices': [27, 28]
    }
}

ALL_FEATURES = [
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

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'DejaVu Sans'],
    'font.size': 10,
    'axes.titlesize': 13,
    'axes.labelsize': 11,
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.3,
})

DARK_BG = '#0f0f23'
CARD_BG = '#1a1a3e'
TEXT_COLOR = '#e0e0f0'
MUTED = '#7777aa'
GRID_COLOR = '#2a2a5a'


# =========================================================================
# FIGURE 1: Feature Taxonomy Tree
# =========================================================================
def fig1_feature_taxonomy():
    fig, ax = plt.subplots(figsize=(14, 9), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)
    ax.set_xlim(-1, 13)
    ax.set_ylim(-1, 10)
    ax.axis('off')

    # Title
    ax.text(6, 9.4, '28 Network Flow Features — Taxonomy',
            ha='center', va='center', fontsize=18, fontweight='bold', color=TEXT_COLOR)
    ax.text(6, 8.9, 'Extracted in real-time on Raspberry Pi using Scapy packet capture',
            ha='center', va='center', fontsize=10, color=MUTED)

    # Root node
    root_box = FancyBboxPatch((4.2, 7.8), 3.6, 0.8, boxstyle="round,pad=0.15",
                               facecolor='#2a2a6a', edgecolor='#4f8cff', linewidth=2)
    ax.add_patch(root_box)
    ax.text(6, 8.2, 'Raw Network Packets\n(5-tuple flow aggregation)',
            ha='center', va='center', fontsize=10, fontweight='bold', color=TEXT_COLOR)

    # Category positions (x, y)
    cats = list(FEATURE_CATEGORIES.items())
    n_cats = len(cats)
    positions = []
    x_start = 0.5
    x_spacing = (12 - 1) / (n_cats - 1)
    for i in range(n_cats):
        positions.append((x_start + i * x_spacing, 5.8))

    # Draw categories and connections
    for idx, ((cat_name, cat_data), (cx, cy)) in enumerate(zip(cats, positions)):
        # Connection from root to category
        ax.annotate('', xy=(cx, cy + 0.65), xytext=(6, 7.8),
                     arrowprops=dict(arrowstyle='->', color=cat_data['color'],
                                     lw=1.5, connectionstyle='arc3,rad=0'))

        # Category box
        box_w, box_h = 1.8, 0.9
        cat_box = FancyBboxPatch((cx - box_w/2, cy - box_h/2 + 0.2), box_w, box_h,
                                  boxstyle="round,pad=0.12",
                                  facecolor=cat_data['color'] + '22',
                                  edgecolor=cat_data['color'], linewidth=1.8)
        ax.add_patch(cat_box)
        ax.text(cx, cy + 0.65, cat_name, ha='center', va='center',
                fontsize=8.5, fontweight='bold', color=cat_data['color'])

        # Count badge
        count = len(cat_data['features'])
        ax.text(cx + box_w/2 - 0.15, cy + 0.2 + box_h/2 - 0.1, str(count),
                ha='center', va='center', fontsize=7, fontweight='bold',
                color='white',
                bbox=dict(boxstyle='round,pad=0.15', facecolor=cat_data['color'], edgecolor='none'))

        # Feature list below
        for fi, feat in enumerate(cat_data['features']):
            fy = cy - 0.5 - fi * 0.42
            ax.text(cx, fy, f"#{cat_data['indices'][fi]}  {feat}",
                    ha='center', va='center', fontsize=7,
                    fontfamily='monospace', color=MUTED,
                    bbox=dict(boxstyle='round,pad=0.1', facecolor=CARD_BG,
                              edgecolor=GRID_COLOR, linewidth=0.5))

    # Footer
    ax.text(6, -0.5, 'Total: 28 features • 6 categories • Extracted per network flow (5-tuple)',
            ha='center', fontsize=9, color=MUTED, style='italic')

    path = os.path.join(OUT_DIR, 'fig1_feature_taxonomy.png')
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# =========================================================================
# FIGURE 2: Feature Extraction Pipeline (End-to-End)
# =========================================================================
def fig2_extraction_pipeline():
    fig, ax = plt.subplots(figsize=(16, 5), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)
    ax.set_xlim(-0.5, 16)
    ax.set_ylim(-0.5, 5)
    ax.axis('off')

    ax.text(8, 4.6, 'Real-Time Feature Extraction Pipeline on Raspberry Pi',
            ha='center', fontsize=16, fontweight='bold', color=TEXT_COLOR)

    # Pipeline stages
    stages = [
        {'x': 0.5, 'label': 'Network\nTraffic', 'sub': 'TCP/UDP\nPackets', 'icon': '[NET]', 'color': '#4f8cff'},
        {'x': 3.2, 'label': 'Scapy\nCapture', 'sub': 'sniff() on\neth0/wlan0', 'icon': '[CAP]', 'color': '#00d4ff'},
        {'x': 5.9, 'label': 'Packet\nParsing', 'sub': 'IP, TCP/UDP\nHeader Fields', 'icon': '[PKT]', 'color': '#a855f7'},
        {'x': 8.6, 'label': '5-Tuple\nFlow Agg.', 'sub': 'src/dst IP:Port\n+ Protocol', 'icon': '[FLW]', 'color': '#ffa502'},
        {'x': 11.3, 'label': 'Feature\nExtraction', 'sub': '28 Statistical\nFeatures', 'icon': '[FEX]', 'color': '#2ed573'},
        {'x': 14.0, 'label': 'DNN\nInference', 'sub': '28->128->64->1\nSigmoid -> [0,1]', 'icon': '[DNN]', 'color': '#ff4757'},
    ]

    for i, s in enumerate(stages):
        # Box
        bw, bh = 2.0, 2.8
        box = FancyBboxPatch((s['x'] - bw/2, 0.5), bw, bh,
                              boxstyle="round,pad=0.2",
                              facecolor=s['color'] + '15',
                              edgecolor=s['color'], linewidth=2)
        ax.add_patch(box)

        # Text
        ax.text(s['x'], 3.0, s['icon'], ha='center', va='center', fontsize=11,
                fontweight='bold', color=s['color'],
                bbox=dict(boxstyle='round,pad=0.15', facecolor=s['color']+'22', edgecolor=s['color']))
        ax.text(s['x'], 2.2, s['label'], ha='center', va='center',
                fontsize=10, fontweight='bold', color=TEXT_COLOR)
        ax.text(s['x'], 1.2, s['sub'], ha='center', va='center',
                fontsize=8, color=MUTED, linespacing=1.4)

        # Arrow to next
        if i < len(stages) - 1:
            next_x = stages[i + 1]['x']
            ax.annotate('', xy=(next_x - 1.15, 1.9), xytext=(s['x'] + 1.15, 1.9),
                         arrowprops=dict(arrowstyle='->', color='#555588',
                                         lw=2, connectionstyle='arc3,rad=0'))

    # Annotations
    ax.text(8, 0.1, 'Raspberry Pi 4B (1.5 GHz ARM Cortex-A72, 4 GB RAM)',
            ha='center', fontsize=9, color=MUTED, style='italic',
            bbox=dict(boxstyle='round,pad=0.3', facecolor=CARD_BG, edgecolor=GRID_COLOR))

    path = os.path.join(OUT_DIR, 'fig2_extraction_pipeline.png')
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# =========================================================================
# FIGURE 3: Normal vs Attack Feature Distribution
# =========================================================================
def fig3_normal_vs_attack():
    np.random.seed(42)

    # Simulated normalized feature values
    normal_vals = np.clip(np.random.normal(0.3, 0.12, 28), 0.02, 0.7)
    attack_vals = normal_vals.copy()

    # Attack signatures: certain features spike
    spike_indices = {
        1: 3.5,   # total_fwd_packets (DDoS)
        11: 4.0,  # flow_bytes_per_sec
        12: 3.8,  # flow_packets_per_sec
        19: 2.5,  # psh_flag_count
        20: 5.0,  # syn_flag_count (SYN flood)
        21: 3.0,  # rst_flag_count (port scan)
    }
    # Features that drop during attacks
    drop_indices = {
        0: 0.3,   # flow_duration (short bursts)
        13: 0.2,  # flow_iat_mean (very fast)
        16: 0.15, # fwd_iat_mean
        24: 0.4,  # down_up_ratio
    }

    for idx, mult in spike_indices.items():
        attack_vals[idx] = min(normal_vals[idx] * mult, 1.0)
    for idx, mult in drop_indices.items():
        attack_vals[idx] = normal_vals[idx] * mult

    # Short feature labels
    short_names = [f.replace('_', '\n') if len(f) > 15 else f for f in ALL_FEATURES]

    fig, ax = plt.subplots(figsize=(16, 7), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)

    x = np.arange(28)
    width = 0.35

    bars1 = ax.bar(x - width/2, normal_vals, width, label='Normal Traffic',
                    color='#4f8cff', edgecolor='#4f8cff', alpha=0.85, zorder=3)
    bars2 = ax.bar(x + width/2, attack_vals, width, label='Attack Traffic',
                    color='#ff4757', edgecolor='#ff4757', alpha=0.85, zorder=3)

    # Highlight key discriminative features
    for idx in spike_indices:
        ax.bar(x[idx] + width/2, attack_vals[idx], width,
               color='#ff4757', edgecolor='#ffcc00', linewidth=2, alpha=0.95, zorder=4)

    ax.set_xlabel('Feature Index', color=TEXT_COLOR)
    ax.set_ylabel('Normalized Value', color=TEXT_COLOR)
    ax.set_title('Feature Distribution: Normal Traffic vs Attack Traffic',
                  fontsize=15, fontweight='bold', color=TEXT_COLOR, pad=15)

    ax.set_xticks(x)
    ax.set_xticklabels([f'F{i+1}' for i in range(28)], fontsize=8, color=MUTED)
    ax.tick_params(axis='y', colors=MUTED)
    ax.set_ylim(0, 1.15)
    ax.grid(axis='y', color=GRID_COLOR, alpha=0.5, linestyle='--')
    ax.spines['bottom'].set_color(GRID_COLOR)
    ax.spines['left'].set_color(GRID_COLOR)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    legend = ax.legend(loc='upper right', fontsize=10, facecolor=CARD_BG,
                        edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR)

    # Annotate key features
    annotations = {20: 'SYN flood\nspike', 12: 'High\npkt rate', 21: 'RST\nspike'}
    for idx, label in annotations.items():
        ax.annotate(label, xy=(idx + width/2, attack_vals[idx]),
                     xytext=(idx + 1.2, attack_vals[idx] + 0.12),
                     fontsize=7, color='#ffcc00', fontweight='bold',
                     arrowprops=dict(arrowstyle='->', color='#ffcc00', lw=1),
                     ha='center')

    # Feature name reference below
    ref_text = '  '.join([f'F{i+1}={ALL_FEATURES[i]}' for i in range(28)])
    # Split into 2 lines
    mid = 14
    line1 = '  |  '.join([f'F{i+1}: {ALL_FEATURES[i]}' for i in range(mid)])
    line2 = '  |  '.join([f'F{i+1}: {ALL_FEATURES[i]}' for i in range(mid, 28)])
    fig.text(0.5, -0.02, line1, ha='center', fontsize=6, color=MUTED, fontfamily='monospace')
    fig.text(0.5, -0.05, line2, ha='center', fontsize=6, color=MUTED, fontfamily='monospace')

    path = os.path.join(OUT_DIR, 'fig3_normal_vs_attack.png')
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# =========================================================================
# FIGURE 4: Feature Category Pie + Radar Chart
# =========================================================================
def fig4_category_overview():
    fig = plt.figure(figsize=(14, 6), facecolor=DARK_BG)
    gs = GridSpec(1, 2, width_ratios=[1, 1.3], wspace=0.35)

    # --- Pie Chart ---
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(DARK_BG)

    cat_names = list(FEATURE_CATEGORIES.keys())
    cat_counts = [len(v['features']) for v in FEATURE_CATEGORIES.values()]
    cat_colors = [v['color'] for v in FEATURE_CATEGORIES.values()]

    wedges, texts, autotexts = ax1.pie(
        cat_counts, labels=[n.replace('\n', ' ') for n in cat_names],
        colors=cat_colors, autopct='%1.0f%%',
        pctdistance=0.75, startangle=90,
        wedgeprops=dict(width=0.45, edgecolor=DARK_BG, linewidth=2),
        textprops=dict(color=TEXT_COLOR, fontsize=9)
    )
    for at in autotexts:
        at.set_color('white')
        at.set_fontweight('bold')
        at.set_fontsize(8)

    ax1.set_title('Feature Category Distribution', fontsize=13,
                   fontweight='bold', color=TEXT_COLOR, pad=15)
    ax1.text(0, 0, '28\nFeatures', ha='center', va='center',
             fontsize=14, fontweight='bold', color=TEXT_COLOR)

    # --- Radar Chart: Category importance for attack detection ---
    ax2 = fig.add_subplot(gs[1], projection='polar')
    ax2.set_facecolor(DARK_BG)

    categories_short = ['Flow\nStats', 'Pkt\nCount', 'Pkt\nSize', 'IAT', 'TCP\nFlags', 'Header\nLen']
    N = len(categories_short)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    # Importance scores (how much they help detect attacks)
    normal_imp = [0.6, 0.5, 0.55, 0.65, 0.3, 0.4]
    attack_imp = [0.85, 0.7, 0.6, 0.9, 0.95, 0.45]
    normal_imp += normal_imp[:1]
    attack_imp += attack_imp[:1]

    ax2.plot(angles, normal_imp, 'o-', color='#4f8cff', linewidth=2, markersize=6, label='Normal Profile')
    ax2.fill(angles, normal_imp, alpha=0.15, color='#4f8cff')
    ax2.plot(angles, attack_imp, 's-', color='#ff4757', linewidth=2, markersize=6, label='Attack Profile')
    ax2.fill(angles, attack_imp, alpha=0.15, color='#ff4757')

    ax2.set_xticks(angles[:-1])
    ax2.set_xticklabels(categories_short, fontsize=8, color=TEXT_COLOR)
    ax2.set_ylim(0, 1.1)
    ax2.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax2.set_yticklabels(['0.25', '0.50', '0.75', '1.00'], fontsize=7, color=MUTED)
    ax2.spines['polar'].set_color(GRID_COLOR)
    ax2.grid(color=GRID_COLOR, alpha=0.5)
    ax2.set_title('Feature Category Importance\nfor Attack Detection', fontsize=13,
                   fontweight='bold', color=TEXT_COLOR, pad=20)
    ax2.legend(loc='lower right', fontsize=9, facecolor=CARD_BG,
               edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR,
               bbox_to_anchor=(1.25, -0.05))

    path = os.path.join(OUT_DIR, 'fig4_category_overview.png')
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# =========================================================================
# FIGURE 5: DNN Model Architecture
# =========================================================================
def fig5_model_architecture():
    fig, ax = plt.subplots(figsize=(12, 6), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)
    ax.set_xlim(-1, 11)
    ax.set_ylim(-1, 7)
    ax.axis('off')

    ax.text(5, 6.5, 'SimpleDNN Architecture — Anomaly Detection Model',
            ha='center', fontsize=15, fontweight='bold', color=TEXT_COLOR)

    layers = [
        {'x': 1, 'n': 10, 'label': 'Input Layer\n(28 features)', 'color': '#4f8cff', 'actual': 28},
        {'x': 4, 'n': 8, 'label': 'Hidden Layer 1\n(128 neurons + ReLU)', 'color': '#a855f7', 'actual': 128},
        {'x': 7, 'n': 5, 'label': 'Hidden Layer 2\n(64 neurons + ReLU)', 'color': '#ffa502', 'actual': 64},
        {'x': 10, 'n': 1, 'label': 'Output\n(1 neuron + Sigmoid)', 'color': '#ff4757', 'actual': 1},
    ]

    all_positions = []

    for layer in layers:
        positions = []
        n = layer['n']
        total_h = min(n * 0.45, 4.5)
        start_y = 3 - total_h / 2

        for i in range(n):
            y = start_y + i * (total_h / max(n - 1, 1))
            circle = plt.Circle((layer['x'], y), 0.15,
                                 facecolor=layer['color'] + '33',
                                 edgecolor=layer['color'], linewidth=1.5, zorder=5)
            ax.add_patch(circle)
            positions.append((layer['x'], y))

        # Dots for truncated layers
        if layer['actual'] > n:
            mid_y = 3
            ax.text(layer['x'], mid_y, '...', ha='center', va='center',
                    fontsize=14, color=MUTED, zorder=6)

        # Label
        ax.text(layer['x'], -0.3, layer['label'], ha='center', va='top',
                fontsize=9, fontweight='bold', color=layer['color'])

        all_positions.append(positions)

    # Draw connections between adjacent layers (sample)
    for li in range(len(all_positions) - 1):
        src = all_positions[li]
        dst = all_positions[li + 1]
        for s in src[::2]:  # Sample every other to avoid clutter
            for d in dst[::2]:
                ax.plot([s[0] + 0.15, d[0] - 0.15], [s[1], d[1]],
                        color='#333366', linewidth=0.4, alpha=0.5, zorder=1)

    # Output annotation
    ax.annotate('Score in [0, 1]\nsigmoid(x) = 1/(1+exp(-x))\n\nThreshold = 0.7',
                 xy=(10, 3), xytext=(10, 5.5),
                 fontsize=9, color='#ff4757', ha='center',
                 fontfamily='monospace',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor=CARD_BG,
                           edgecolor='#ff4757', linewidth=1),
                 arrowprops=dict(arrowstyle='->', color='#ff4757', lw=1.5))

    path = os.path.join(OUT_DIR, 'fig5_model_architecture.png')
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# =========================================================================
# Run all
# =========================================================================
if __name__ == '__main__':
    print("Generating research paper figures...\n")
    fig1_feature_taxonomy()
    fig2_extraction_pipeline()
    fig3_normal_vs_attack()
    fig4_category_overview()
    fig5_model_architecture()
    print(f"\nAll figures saved to: {OUT_DIR}")
