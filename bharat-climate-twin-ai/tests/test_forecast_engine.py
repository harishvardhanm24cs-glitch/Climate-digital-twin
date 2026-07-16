import os
import sys
import unittest
import datetime
import tempfile
import torch
import pandas as pd

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.prediction.forecast_engine import (
    LSTMForecastModel,
    GRUForecastModel,
    TransformerForecastModel,
    AIForecastEngine
)


class TestAIForecastEngine(unittest.TestCase):
    def setUp(self):
        self.config = {
            "model_type": "lstm",
            "weights_path": "mock_weights/",
            "target_variables": ["rainfall", "max_temperature", "min_temperature"],
            "prediction_horizons": [1, 3, 7, 30],
            "input_dim": 18,
            "hidden_dim": 16, # Must be divisible by 4 (heads)
            "output_dim": 12  # 3 targets * 4 horizons
        }
        
        self.engine = AIForecastEngine(self.config)
        self.test_date = datetime.date(2026, 6, 25)
        self.mock_features = {
            "rainfall": 10.0,
            "max_temperature": 32.5,
            "min_temperature": 22.5,
            "temperature_range": 10.0,
            "rainfall_trend": 2.0,
            "temperature_trend": 0.5,
            "season": "Monsoon",
            "latitude_sin": 0.22,
            "latitude_cos": 0.97,
            "longitude_sin": 0.98,
            "longitude_cos": 0.17
        }

    def test_pytorch_models_forward_pass(self):
        """Verify forward pass of LSTM, GRU, and Transformer PyTorch model architectures."""
        # Batch size = 2, Seq length = 5, Input dim = 18
        dummy_input = torch.randn(2, 5, 18)
        
        # 1. LSTM
        lstm_model = LSTMForecastModel(input_dim=18, hidden_dim=32, output_dim=12)
        out_lstm = lstm_model(dummy_input)
        self.assertEqual(out_lstm.shape, (2, 12))
        
        # 2. GRU
        gru_model = GRUForecastModel(input_dim=18, hidden_dim=32, output_dim=12)
        out_gru = gru_model(dummy_input)
        self.assertEqual(out_gru.shape, (2, 12))
        
        # 3. Transformer (d_model hidden_dim=32 is divisible by num_heads=4)
        trans_model = TransformerForecastModel(input_dim=18, hidden_dim=32, output_dim=12, num_heads=4)
        out_trans = trans_model(dummy_input)
        self.assertEqual(out_trans.shape, (2, 12))

    def test_engine_configurations(self):
        """Verify that AIForecastEngine instantiates correct model types based on configurations."""
        configs = ["random_forest", "xgboost", "lstm", "gru", "transformer"]
        for m_type in configs:
            cfg = dict(self.config)
            cfg["model_type"] = m_type
            engine = AIForecastEngine(cfg)
            self.assertEqual(engine.model_type, m_type)

    def test_run_forecast(self):
        """Verify run_forecast maps outputs across 1, 3, 7, 30 days horizons."""
        preds = self.engine.run_forecast("GRID_01", self.mock_features, self.test_date)
        
        # Output should contain 4 records corresponding to the 4 horizons
        self.assertEqual(len(preds), 4)
        
        horizons_found = [p["horizon_days"] for p in preds]
        self.assertEqual(horizons_found, [1, 3, 7, 30])
        
        # Validate target dates
        expected_dates = [
            (self.test_date + datetime.timedelta(days=hz)).isoformat()
            for hz in [1, 3, 7, 30]
        ]
        found_dates = [p["target_date"] for p in preds]
        self.assertEqual(found_dates, expected_dates)

        # Validate predicted variables exist
        for p in preds:
            self.assertIn("predicted_rainfall", p)
            self.assertIn("predicted_max_temperature", p)
            self.assertIn("predicted_min_temperature", p)
            self.assertGreaterEqual(p["predicted_rainfall"], 0.0)

    def test_store_predictions(self):
        """Verify predictions are serialized and saved in JSON and CSV formats."""
        preds = self.engine.run_forecast("GRID_01", self.mock_features, self.test_date)
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            json_path, csv_path = self.engine.store_predictions(preds, tmp_dir)
            
            self.assertTrue(os.path.exists(json_path))
            self.assertTrue(os.path.exists(csv_path))
            
            # Read back and verify CSV
            df = pd.read_csv(csv_path)
            self.assertEqual(len(df), 4)
            self.assertIn("grid_id", df.columns)
            self.assertIn("predicted_rainfall", df.columns)


if __name__ == "__main__":
    unittest.main()
