import matplotlib.pyplot as plt
import numpy as np
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import seaborn as sns
import torch

class Visualizer:
    def __init__(self):
        pass

    def plot_learning_curve(self, accuracies, rounds, filename='learning_curve.png'):
        plt.figure(figsize=(10, 6))
        plt.plot(range(1, rounds + 1), accuracies, marker='o', linestyle='-', color='b')
        plt.title('Clustered Federated Learning Accuracy over Rounds')
        plt.xlabel('Round')
        plt.ylabel('Average Client Accuracy')
        plt.xticks(range(1, rounds + 1))
        plt.grid(True)
        plt.savefig(filename)
        plt.close()
        print(f"Saved {filename}")

    def plot_clusters(self, client_updates, client_cluster_map, filename='cluster_visualization.png'):
        # client_updates: {client_id: state_dict}
        # client_cluster_map: {client_id: cluster_id}
        
        client_ids = list(client_updates.keys())
        if not client_ids:
            return

        # Flatten weights
        flat_weights = []
        labels = []
        for cid in client_ids:
            weights = torch.cat([p.view(-1) for p in client_updates[cid].values()]).cpu().numpy()
            flat_weights.append(weights)
            labels.append(client_cluster_map.get(cid, -1))
            
        flat_weights = np.array(flat_weights)
        
        # PCA or t-SNE
        if len(client_ids) > 1:
            # Reduce to 2D
            if len(client_ids) < 5:
                 pca = PCA(n_components=2)
                 embedded = pca.fit_transform(flat_weights)
                 method = "PCA"
            else:
                 # Perplexity must be less than n_samples
                 perp = min(30, len(client_ids) - 1)
                 tsne = TSNE(n_components=2, perplexity=perp, random_state=42)
                 embedded = tsne.fit_transform(flat_weights)
                 method = "t-SNE"
            
            plt.figure(figsize=(10, 8))
            scatter = plt.scatter(embedded[:, 0], embedded[:, 1], c=labels, cmap='viridis', s=100)
            plt.colorbar(scatter, label='Cluster ID')
            plt.title(f'Client Clusters Visualization ({method})')
            plt.xlabel('Dimension 1')
            plt.ylabel('Dimension 2')
            plt.grid(True)
            plt.savefig(filename)
            plt.close()
            print(f"Saved {filename}")

    def plot_algorithm_comparison(self, accuracies_dict, rounds, filename='fl_comparison.png'):
        plt.figure(figsize=(10, 6))
        
        colors = {'FedAvg': 'r', 'FedNova': 'g', 'Clustered FL': 'b'}
        markers = {'FedAvg': 'x', 'FedNova': 's', 'Clustered FL': 'o'}
        
        for algo_name, accuracies in accuracies_dict.items():
            color = colors.get(algo_name, 'k')
            marker = markers.get(algo_name, '.')
            plt.plot(range(1, rounds + 1), accuracies, marker=marker, linestyle='-', color=color, label=algo_name)
            
        plt.title('Algorithm Comparison: Accuracy vs Rounds (Non-IID)')
        plt.xlabel('Round')
        plt.ylabel('Average Client Accuracy')
        plt.xticks(range(1, rounds + 1))
        plt.legend()
        plt.grid(True)
        plt.savefig(filename)
        plt.close()
        print(f"Saved {filename}")
