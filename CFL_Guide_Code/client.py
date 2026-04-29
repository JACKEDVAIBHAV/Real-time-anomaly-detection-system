import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import copy

class Client:
    def __init__(self, client_id, dataset, input_dim, device='cpu'):
        self.client_id = client_id
        self.device = device
        self.X, self.y = dataset
        self.X = self.X.to(device)
        self.y = self.y.to(device)
        
        # Create DataLoader for mini-batch training
        self.dataset = TensorDataset(self.X, self.y)
        self.dataloader = DataLoader(self.dataset, batch_size=32, shuffle=True)
        
    def train(self, global_model, epochs=5, lr=0.01):
        # Local model initialized with global weights
        model = copy.deepcopy(global_model)
        model.to(self.device)
        model.train()
        
        optimizer = optim.SGD(model.parameters(), lr=lr, momentum=0.9)
        criterion = nn.BCELoss()
        
        epoch_loss = 0
        for _ in range(epochs):
            batch_loss = 0
            for data, target in self.dataloader:
                optimizer.zero_grad()
                output = model(data)
                loss = criterion(output, target)
                loss.backward()
                optimizer.step()
                batch_loss += loss.item()
            epoch_loss += batch_loss / len(self.dataloader)
            
        # Return updated state dict and loss
        return model.state_dict(), epoch_loss

    def evaluate(self, model):
        model.eval()
        model.to(self.device)
        criterion = nn.BCELoss()
        with torch.no_grad():
            output = model(self.X)
            loss = criterion(output, self.y)
            preds = (output > 0.5).float()
            accuracy = (preds == self.y).float().mean()
        return loss.item(), accuracy.item()
