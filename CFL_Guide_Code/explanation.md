# Clustered Federated Learning (CFL) Code Guide

This folder contains the core implementation of the Clustered Federated Learning (CFL) system. The architecture is modularly separated to clearly distinguish between the orchestration loop, the centralized server aggregation, the local client training, and the underlying machine learning models.

## Overview of the Files

### 1. `main.py`
**Purpose:** This is the primary orchestrator for the simulation.
**Explanation:** 
- It sets up the overall environment (number of clients, number of communication rounds, clusters).
- It initializes the dataset using `data_loader.py` and partitions it among the clients.
- It instantiates the `Server` and the required number of `Client` instances.
- **The Core Loop:** It runs the main Federated Learning loop. In each round, it iterates over all clients, triggers their local training, gathers their weight updates, and then calls the server to re-cluster the clients and aggregate the weights.

### 2. `server.py`
**Purpose:** Implements the Centralized Aggregation and Clustering logic.
**Explanation:**
- Contains the `Server` class, which tracks the global model (or multiple models, one for each cluster).
- **Clustering Logic:** Includes the `update_clusters()` method which calculates the **cosine similarity** between the weight updates of different clients to group them into compatible optimization landscapes.
- **Aggregation:** Includes `aggregate_cluster()`, which performs the federated averaging of weights exclusively for clients belonging to the same cluster, preventing weight divergence caused by non-IID data.

### 3. `client.py`
**Purpose:** Simulates the local training on an Edge Node (like a Raspberry Pi).
**Explanation:**
- Contains the `Client` class.
- When `client.train()` is called, it downloads the latest model weights for its specific cluster from the server.
- It performs local training using standard PyTorch loops (forward pass, calculating loss, backward pass, optimizer steps) on its local slice of the dataset.
- It returns its locally updated weights to the server for the next round of aggregation.

### 4. `models.py`
**Purpose:** Defines the Neural Network Architecture.
**Explanation:**
- Contains the `SimpleDNN` (Deep Neural Network) PyTorch class.
- This represents the actual underlying machine learning model that the federated system is collaboratively training to perform anomaly detection.

### 5. `data_loader.py`
**Purpose:** Handles data preparation and distribution.
**Explanation:**
- Contains the `DataLoaderFL` class.
- It is responsible for reading the dataset, applying necessary scaling/normalization, and most importantly, partitioning the dataset among the `N` clients. It allows for setting up both IID (Independent and Identically Distributed) and Non-IID data splits to test the robustness of the clustering algorithm.
