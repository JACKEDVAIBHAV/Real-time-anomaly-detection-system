import torch
import sys
import os
import copy
import numpy as np
import argparse
import collections

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.data_loader import DataLoaderFL
from ml.models import SimpleDNN
from rpi_agent.client import Client
from server.server import Server
from scripts.visualizer import Visualizer

def run_fedavg(clients, global_model, num_rounds):
    avg_accuracies = []
    current_model = copy.deepcopy(global_model)
    
    for round_num in range(num_rounds):
        client_updates = {}
        total_data_points = sum(len(c.dataset) for c in clients)
        
        # Local Training
        for client in clients:
            # We train starting from current_model
            new_weights, _ = client.train(current_model, epochs=5)
            client_updates[client.client_id] = (new_weights, len(client.dataset))
            
        # Aggregation
        avg_state = copy.deepcopy(current_model.state_dict())
        for key in avg_state.keys():
            avg_state[key] = torch.zeros_like(avg_state[key], dtype=torch.float32)
            for cid, (update, data_size) in client_updates.items():
                weight = data_size / total_data_points
                avg_state[key] += update[key].float() * weight
                
        current_model.load_state_dict(avg_state)
        
        # Evaluation
        accuracies = []
        for client in clients:
            _, acc = client.evaluate(current_model)
            accuracies.append(acc)
            
        avg_acc = np.mean(accuracies)
        avg_accuracies.append(avg_acc)
        print(f"Round {round_num+1}/{num_rounds} - FedAvg Accuracy: {avg_acc:.4f}")
        
    return avg_accuracies

def run_fednova(clients, global_model, num_rounds, batch_size=32):
    # FedNova normalizes updates by local steps
    avg_accuracies = []
    current_model = copy.deepcopy(global_model)
    
    for round_num in range(num_rounds):
        client_updates = {}
        client_steps = {}
        total_data_points = sum(len(c.dataset) for c in clients)
        
        # Local Training
        for client in clients:
            old_weights = copy.deepcopy(current_model.state_dict())
            new_weights, _ = client.train(current_model, epochs=5)
            
            # calculate steps for this client
            steps = len(client.dataset) / batch_size
            if steps == 0: steps = 1 # fallback
            client_steps[client.client_id] = steps
            
            # calculate gradient (Delta)
            delta = {}
            for k in new_weights.keys():
                delta[k] = old_weights[k].float() - new_weights[k].float()
                
            client_updates[client.client_id] = (delta, len(client.dataset))
            
        # FedNova aggregation tau_eff
        tau_eff = 0
        for cid, steps in client_steps.items():
            weight = client_updates[cid][1] / total_data_points
            tau_eff += weight * steps
            
        avg_delta = copy.deepcopy(current_model.state_dict())
        for key in avg_delta.keys():
            avg_delta[key] = torch.zeros_like(avg_delta[key], dtype=torch.float32)
            for cid, (delta, data_size) in client_updates.items():
                weight = data_size / total_data_points
                normalized_weight = weight * (tau_eff / client_steps[cid])
                avg_delta[key] += delta[key] * normalized_weight
                
        new_global_state = copy.deepcopy(current_model.state_dict())
        for key in new_global_state.keys():
            new_global_state[key] = new_global_state[key].float() - avg_delta[key]
            
        current_model.load_state_dict(new_global_state)
        
        # Evaluation
        accuracies = []
        for client in clients:
            _, acc = client.evaluate(current_model)
            accuracies.append(acc)
            
        avg_acc = np.mean(accuracies)
        avg_accuracies.append(avg_acc)
        print(f"Round {round_num+1}/{num_rounds} - FedNova Accuracy: {avg_acc:.4f}")
        
    return avg_accuracies

def run_clustered_fl(clients, global_model, num_rounds, num_clusters=2):
    # Clustered FL logic
    device = next(global_model.parameters()).device
    server = Server(global_model, global_model.fc1.in_features, device)
    server.init_clusters([c.client_id for c in clients], k=num_clusters)
    
    avg_accuracies = []
    
    for round_num in range(num_rounds):
        client_updates = {}
        for client in clients:
            global_weights = server.get_model_for_client(client.client_id)
            eval_model = copy.deepcopy(global_model)
            eval_model.load_state_dict(global_weights)
            
            new_weights, _ = client.train(eval_model, epochs=8)
            client_updates[client.client_id] = new_weights
            
        if num_clusters > 1:
            server.update_clusters(client_updates, k_clusters=num_clusters)
            
        client_cluster_map = {}
        for cid in range(len(clients)):
            for clust_id, members in server.clusters.items():
                if cid in members:
                    client_cluster_map[cid] = clust_id
                    break
                    
        server.aggregate_cluster(client_updates, client_cluster_map)
        
        accuracies = []
        for client in clients:
            model_weights = server.get_model_for_client(client.client_id)
            eval_model = copy.deepcopy(global_model)
            eval_model.load_state_dict(model_weights)
            _, acc = client.evaluate(eval_model)
            accuracies.append(acc)
            
        avg_acc = np.mean(accuracies)
        avg_accuracies.append(avg_acc)
        print(f"Round {round_num+1}/{num_rounds} - Clustered FL Accuracy: {avg_acc:.4f}")
        
    return avg_accuracies

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--test_run', action='store_true')
    parser.add_argument('--rounds', type=int, default=10)
    parser.add_argument('--clients', type=int, default=10)
    parser.add_argument('--clusters', type=int, default=3)
    parser.add_argument('--beta', type=float, default=0.03)
    args = parser.parse_args()
    
    DATA_PATH = "c:/real_time_anamoly detection_system/data"
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {DEVICE}")
    
    # Fixed seeds for reproducibility
    np.random.seed(42)
    torch.manual_seed(42)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(42)
    
    dl = DataLoaderFL(DATA_PATH)
    X, y = dl.load_and_preprocess()
    
    if args.test_run:
        idx = np.random.choice(X.shape[0], 2000, replace=False)
        X = X[idx]
        y = y[idx]
        
    input_dim = X.shape[1]
    
    # We use non-iid split to clearly show clustered FL advantage
    client_datasets = dl.get_client_data(X, y, args.clients, split_type='non-iid', beta=args.beta)
    
    # Initialize Clients globally so they are shared
    clients = [Client(i, client_datasets[i], input_dim, DEVICE) for i in range(args.clients)]
    
    # Base Global Model
    global_model = SimpleDNN(input_dim).to(DEVICE)
    
    print("\n--- Running FedAvg ---")
    acc_fedavg = run_fedavg(clients, copy.deepcopy(global_model), args.rounds)
    
    print("\n--- Running FedNova ---")
    acc_fednova = run_fednova(clients, copy.deepcopy(global_model), args.rounds)
    
    print("\n--- Running Clustered FL ---")
    acc_cfl = run_clustered_fl(clients, copy.deepcopy(global_model), args.rounds, num_clusters=args.clusters)
    
    print("\n--- Final Results ---")
    print(f"FedAvg    : {acc_fedavg[-1]:.4f}")
    print(f"FedNova   : {acc_fednova[-1]:.4f}")
    print(f"Clustered : {acc_cfl[-1]:.4f}")
    
    accuracies_dict = {
        'FedAvg': acc_fedavg,
        'FedNova': acc_fednova,
        'Clustered FL': acc_cfl
    }
    
    viz = Visualizer()
    viz.plot_algorithm_comparison(accuracies_dict, args.rounds, filename='fl_benchmark_comparison.png')
    print("Benchmark complete. Saved fl_benchmark_comparison.png")

if __name__ == "__main__":
    main()
