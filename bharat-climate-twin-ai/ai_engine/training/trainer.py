import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.ensemble import RandomForestRegressor
from typing import Dict, Any, Tuple, Optional

try:
    import xgboost as xgb
except ImportError:
    xgb = None

from ai_engine.prediction.forecast_engine import LSTMForecastModel, GRUForecastModel, TransformerForecastModel

class ClimateModelTrainer:
    """
    Provides standardized training routines and prediction interfaces for machine learning
    and deep learning climate forecasting architectures.
    """
    
    @staticmethod
    def train_random_forest(params: Dict[str, Any], X: np.ndarray, Y: np.ndarray) -> RandomForestRegressor:
        """Trains a scikit-learn RandomForestRegressor model."""
        n_estimators = params.get("n_estimators", 100)
        max_depth = params.get("max_depth", 10)
        random_state = params.get("random_state", 42)

        model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state
        )
        model.fit(X, Y)
        return model

    @staticmethod
    def train_xgboost(params: Dict[str, Any], X: np.ndarray, Y: np.ndarray) -> Any:
        """Trains an XGBoost Multi-output Regressor model."""
        if xgb is None:
            # Fallback to Random Forest if xgboost library is unavailable
            return ClimateModelTrainer.train_random_forest(params, X, Y)
        
        n_estimators = params.get("n_estimators", 100)
        max_depth = params.get("max_depth", 6)
        learning_rate = params.get("learning_rate", 0.1)

        model = xgb.XGBRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=42
        )
        model.fit(X, Y)
        return model

    @staticmethod
    def train_pytorch_model(params: Dict[str, Any], X: np.ndarray, Y: np.ndarray) -> nn.Module:
        """Trains PyTorch neural network architectures (LSTM, GRU, Transformer)."""
        model_type = params.get("model_type", "lstm").lower()
        epochs = params.get("epochs", 15)
        lr = params.get("lr", 0.001)
        hidden_dim = params.get("hidden_dim", 32)
        
        input_dim = X.shape[1]
        output_dim = Y.shape[1] if Y.ndim > 1 else 1

        if model_type == "gru":
            model = GRUForecastModel(input_dim, hidden_dim, output_dim)
        elif model_type == "transformer":
            model = TransformerForecastModel(input_dim, hidden_dim, output_dim, num_heads=4)
        else:
            model = LSTMForecastModel(input_dim, hidden_dim, output_dim)

        optimizer = optim.Adam(model.parameters(), lr=lr)
        criterion = nn.MSELoss()

        # Format input arrays to sequence tensors: (batch_size, seq_len=1, features)
        x_tensor = torch.tensor(X, dtype=torch.float32).unsqueeze(1)
        y_tensor = torch.tensor(Y, dtype=torch.float32)
        if y_tensor.ndim == 1:
            y_tensor = y_tensor.unsqueeze(1)

        model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            outputs = model(x_tensor)
            loss = criterion(outputs, y_tensor)
            loss.backward()
            optimizer.step()

        model.eval()
        return model

    @staticmethod
    def predict(model: Any, X: np.ndarray) -> np.ndarray:
        """Unified prediction wrapper across model types."""
        if isinstance(model, nn.Module):
            model.eval()
            x_tensor = torch.tensor(X, dtype=torch.float32).unsqueeze(1)
            with torch.no_grad():
                out = model(x_tensor)
            return out.numpy()
        else:
            return model.predict(X)
