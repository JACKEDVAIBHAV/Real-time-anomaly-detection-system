import torch
import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics.pairwise import cosine_similarity
import copy
import collections

class Server:
    def __init__(self, global_model, input_dim, device='cpu'):
        self.global_model = global_model
        self.input_dim = input_dim
        self.device = device
        self.clusters = {} # {cluster_id: [client_ids]}
        self.cluster_models = {} # {cluster_id: model_state_dict}
        
    def init_clusters(self, client_ids, k=2):
       
        print(f"Initializing {k} clusters...")
        # Random assignment initially
        shuffled_ids = np.random.permutation(client_ids)
        split_ids = np.array_split(shuffled_ids, k)
        for i, ids in enumerate(split_ids):
            self.clusters[i] = list(ids)
            self.cluster_models[i] = copy.deepcopy(self.global_model.state_dict())
            
    def aggregate_cluster(self, client_updates, client_cluster_map):
        # client_updates: {client_id: state_dict}
        # client_cluster_map: {client_id: cluster_id}
        
        cluster_updates = collections.defaultdict(list)
        for cid, update in client_updates.items():
            cluster_id = client_cluster_map.get(cid)
            if cluster_id is not None:
                cluster_updates[cluster_id].append(update)
                
        # FedAvg within each cluster
        for cluster_id, updates in cluster_updates.items():
            if not updates:
                continue
            
            avg_state = copy.deepcopy(updates[0])
            for key in avg_state.keys():
                for i in range(1, len(updates)):
                    avg_state[key] += updates[i][key]
                avg_state[key] = torch.div(avg_state[key], len(updates))
            
            self.cluster_models[cluster_id] = avg_state
            
    def update_clusters(self, client_updates, k_clusters=2):
        # Re-cluster based on weight updates (gradients)
        # Flatten weights for clustering
        client_ids = list(client_updates.keys())
        if len(client_ids) < k_clusters:
            return # Not enough clients to cluster
            
        flat_updates = []
        for cid in client_ids:
            update = client_updates[cid]
            # Flatten all parameters into a single vector
            flat_vec = torch.cat([p.view(-1) for p in update.values()]).cpu().numpy()
            flat_updates.append(flat_vec)
            
        flat_updates = np.array(flat_updates)
        
        # Cluster clients using K-Means on flattened weight update vectors
        kmeans = KMeans(n_clusters=k_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(flat_updates)
        
        self.clusters = {}
        for i, label in enumerate(labels):
            cid = client_ids[i]
            if label not in self.clusters:
                self.clusters[label] = []
            self.clusters[label].append(cid)
            
        print(f"Clusters updated: { {k: len(v) for k, v in self.clusters.items()} }")
        
    def get_model_for_client(self, client_id):
        # Find which cluster client belongs to
        for cluster_id, members in self.clusters.items():
            if client_id in members:
                return self.cluster_models[cluster_id]
        # Default fallback
        return self.cluster_models[0]
