import torch
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoaderFL
from models import SimpleDNN
from client import Client
from server import Server
from visualizer import Visualizer
import numpy as np
import matplotlib.pyplot as plt
import copy
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--test_run', action='store_true', help="Run mini validation test")
    parser.add_argument('--rounds', type=int, default=10, help="Number of FL rounds")
    parser.add_argument('--clients', type=int, default=10, help="Number of clients")
    parser.add_argument('--clusters', type=int, default=2, help="Number of clusters")
    args = parser.parse_args()

    # Settings
    DATA_PATH = "c:/real_time_anamoly detection_system"
    NUM_CLIENTS = args.clients
    NUM_ROUNDS = args.rounds

    NUM_CLUSTERS = args.clusters
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {DEVICE}")

    # 1. Load Data
    dl = DataLoaderFL(DATA_PATH)
    X, y = dl.load_and_preprocess()
    
    if args.test_run:
        # Subsmaple for speed
        X = X[:1000]
        y = y[:1000]
        
    input_dim = X.shape[1]
    
    # 2. Partition Data
    client_datasets = dl.get_client_data(X, y, NUM_CLIENTS, split_type='iid') # non-iid logic inside can be enabled
    
    # 3. Init Models and Clients
    global_model = SimpleDNN(input_dim)
    clients = [Client(i, client_datasets[i], input_dim, DEVICE) for i in range(NUM_CLIENTS)]
    server = Server(global_model, input_dim, DEVICE)
    
    # Init clusters randomly first
    server.init_clusters(list(range(NUM_CLIENTS)), k=NUM_CLUSTERS)
    
    avg_accuracies = []
    
    for round_num in range(NUM_ROUNDS):
        print(f"\n--- Round {round_num+1}/{NUM_ROUNDS} ---")
        
        client_updates = {}
        round_loss = []
        
        # Local Training
        for client in clients:
            # Get model specific to this client's cluster
            global_weights = server.get_model_for_client(client.client_id)
            new_weights, loss = client.train(global_model, epochs=1) # Train 1 epoch per round for speed
            client_updates[client.client_id] = new_weights
            round_loss.append(loss)
            
        print(f"Avg Training Loss: {np.mean(round_loss):.4f}")
        
        # Re-cluster clients based on weight update similarity
        
        if NUM_CLUSTERS > 1:
            server.update_clusters(client_updates, k_clusters=NUM_CLUSTERS)
        
        # Aggregation
        # Map each client to its cluster
        client_cluster_map = {}
        for cid in range(NUM_CLIENTS):
            for clust_id, members in server.clusters.items():
                if cid in members:
                    client_cluster_map[cid] = clust_id
                    break
                    
        server.aggregate_cluster(client_updates, client_cluster_map)
        
        # Evaluation
        accuracies = []
        for client in clients:
            # Evaluate using its cluster model
            model_weights = server.get_model_for_client(client.client_id)
            eval_model = copy.deepcopy(global_model)
            eval_model.load_state_dict(model_weights)
            _, acc = client.evaluate(eval_model)
            accuracies.append(acc)
            
        avg_acc = np.mean(accuracies)
        avg_accuracies.append(avg_acc)
        print(f"Avg Client Accuracy: {avg_acc:.4f}")

    # Plot
    plt.figure()
    plt.plot(range(1, NUM_ROUNDS+1), avg_accuracies)
    plt.xlabel('Rounds')
    plt.ylabel('Accuracy')
    plt.xticks(range(1, NUM_ROUNDS+1))
    plt.title('Clustered FL Performance')
    plt.savefig('fl_learning_curve.png')
    print("Saved learning curve to fl_learning_curve.png")

    # Advanced Visualization
    viz = Visualizer()
    viz.plot_learning_curve(avg_accuracies, NUM_ROUNDS, filename='fl_learning_curve_advanced.png')
    
    # Plot final clusters using client model weights
    final_client_updates = {}
    for client in clients:
        final_client_updates[client.client_id] = server.get_model_for_client(client.client_id)
        
    viz.plot_clusters(final_client_updates, client_cluster_map, filename='final_clusters.png')

if __name__ == "__main__":
    main()
