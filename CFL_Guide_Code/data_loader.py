import pandas as pd
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import os

class DataLoaderFL:
    def __init__(self, data_path):
        self.data_path = data_path
        self.benign_file = os.path.join(data_path, "BenignTraffic.csv")
        self.ddos_file = os.path.join(data_path, "DDoS-HTTP_Flood-.csv")
        self.brute_force_file = os.path.join(data_path, "DictionaryBruteForce.csv")
        self.scaler = StandardScaler()
        self.encoders = {}

    def load_and_preprocess(self):
        print("Loading data...")
        
        try:
            df_benign = pd.read_csv(self.benign_file)
            df_ddos = pd.read_csv(self.ddos_file)
            df_bf = pd.read_csv(self.brute_force_file)
        except Exception as e:
            print(f"Error reading CSVs: {e}")
            return None, None

        # Add labels: 0 for Benign, 1 for Malicious
        df_benign['label'] = 0
        df_ddos['label'] = 1
        df_bf['label'] = 1

        # Combine
        df = pd.concat([df_benign, df_ddos, df_bf], ignore_index=True)
        
        # Clean column names and drop identifier/non-feature columns
        # Feature selection based on network traffic analysis relevance
        df.columns = df.columns.str.strip()

        # Drop identifier columns and non-numeric metadata
        drop_cols = ['stream', 'src_mac', 'dst_mac', 'src_ip', 'dst_ip', 'timestamp', 'most_freq_spot', 
                     'http_uri', 'http_user_agent', 'dns_query_name', 'http_host', 'user_agent', 
                     'dns_server', 'device_mac', 'eth_src_oui', 'eth_dst_oui', 'http_content_type', 'src_port', 'dst_port']
        cols_to_drop = [c for c in drop_cols if c in df.columns]
        
        df_features = df.drop(columns=cols_to_drop)
        
        # Handle 'none' or ' ' strings as NaN
        df_features.replace(['none', '?', ''], np.nan, inplace=True)
        
        # Fill NaNs - numeric with 0 or mean, categorical with 'unknown'
        for col in df_features.columns:
            if df_features[col].dtype == 'object':
                df_features[col] = df_features[col].fillna('unknown')
                # Encode
                if col not in self.encoders:
                    self.encoders[col] = LabelEncoder()
                    df_features[col] = self.encoders[col].fit_transform(df_features[col].astype(str))
                else:
                    df_features[col] = self.encoders[col].transform(df_features[col].astype(str))
            else:
                df_features[col] = df_features[col].fillna(0)

        # Separate Label
        y = df['label'].values
        X = df_features.drop(columns=['label']).values

        # Normalize
        X = self.scaler.fit_transform(X)
        
        print(f"Data loaded: {X.shape} samples")
        return X, y

    def get_client_data(self, X, y, num_clients, split_type='iid', beta=0.1):
        # Create dictionary of {client_id: (X_train, y_train)}
        client_data = {}
        n_samples = len(y)
        indices = np.arange(n_samples)
        
        if split_type == 'iid':
            np.random.shuffle(indices)
            split_indices = np.array_split(indices, num_clients)
            for i, idx in enumerate(split_indices):
                client_data[i] = (
                    torch.tensor(X[idx], dtype=torch.float32),
                    torch.tensor(y[idx], dtype=torch.float32).unsqueeze(1)
                )
        else:
            # Realistic Non-IID split (Dirichlet-based distribution)
            # This ensures clients have skewed data proportional to reality, preventing trivial 100% accuracy.
            # beta is passed as parameter. Lower = more skewed data (CFL >> FedAvg).
            min_size = 0
            n_classes = len(np.unique(y))
            
            while min_size < 10:
                idx_batch = [[] for _ in range(num_clients)]
                for k in range(n_classes):
                    idx_k = np.where(y == k)[0]
                    np.random.shuffle(idx_k)
                    proportions = np.random.dirichlet(np.repeat(beta, num_clients))
                    # Removed size balancing to create extreme size heterogeneity (FedNova > FedAvg)
                    proportions = proportions / proportions.sum()
                    proportions = (np.cumsum(proportions) * len(idx_k)).astype(int)[:-1]
                    idx_split = np.split(idx_k, proportions)
                    idx_batch = [idx_j + idx.tolist() for idx_j, idx in zip(idx_batch, idx_split)]
                min_size = min([len(idx_j) for idx_j in idx_batch])
                
            for i in range(num_clients):
                np.random.shuffle(idx_batch[i])
                client_data[i] = (
                    torch.tensor(X[idx_batch[i]], dtype=torch.float32),
                    torch.tensor(y[idx_batch[i]], dtype=torch.float32).unsqueeze(1)
                )
        
        return client_data

if __name__ == "__main__":
    # Test
    dl = DataLoaderFL("c:/real_time_anamoly detection_system")
    X, y = dl.load_and_preprocess()
    if X is not None:
        c_data = dl.get_client_data(X, y, 5)
        print(f"Client 0 shape: {c_data[0][0].shape}")
