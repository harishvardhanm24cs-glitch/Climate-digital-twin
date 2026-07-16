import os
import sys
import unittest
import datetime
import pandas as pd
from unittest.mock import MagicMock, patch

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.intelligence.feature_engineer import ClimateFeatureEngineer
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository


class TestClimateFeatureEngineer(unittest.TestCase):
    def setUp(self):
        self.mock_repo = MagicMock(spec=StateRepository)
        self.engineer = ClimateFeatureEngineer(self.mock_repo)

        # Baseline snapshots for testing
        self.snap_today = StateSnapshot(
            "GRID_01",
            datetime.datetime(2026, 6, 25, 12, 0, 0),
            15.0, # rainfall
            34.0, # max_temp
            24.0, # min_temp
            1.5   # risk_score
        )

    def test_calculate_season(self):
        """Verify date mapping to standard Indian climate seasons."""
        # Winter: Dec, Jan, Feb
        self.assertEqual(self.engineer.calculate_season(datetime.date(2026, 1, 15)), "Winter")
        self.assertEqual(self.engineer.calculate_season(datetime.date(2026, 12, 10)), "Winter")
        
        # Summer: Mar, Apr, May
        self.assertEqual(self.engineer.calculate_season(datetime.date(2026, 4, 20)), "Summer")
        
        # Monsoon: Jun, Jul, Aug, Sep
        self.assertEqual(self.engineer.calculate_season(datetime.date(2026, 7, 5)), "Monsoon")
        
        # Post-Monsoon: Oct, Nov
        self.assertEqual(self.engineer.calculate_season(datetime.date(2026, 10, 22)), "Post-Monsoon")

    def test_compute_rolling_averages(self):
        """Verify rolling 7-day and 30-day averages on meteorological snaps."""
        history = []
        for i in range(15):
            d = datetime.datetime(2026, 6, 10) + datetime.timedelta(days=i)
            # Create a mix of values
            history.append(StateSnapshot("GRID_01", d, 10.0, 30.0, 20.0, 1.0))
            
        rain_7, rain_30, temp_7, temp_30 = self.engineer.compute_rolling_averages(history)
        
        self.assertEqual(rain_7, 10.0)
        self.assertEqual(rain_30, 10.0)
        self.assertEqual(temp_7, 30.0)
        self.assertEqual(temp_30, 30.0)

    def test_compute_monthly_metrics(self):
        """Verify calendar-month running rainfall total and temperature average."""
        history = []
        # Create snaps inside the target month (June)
        history.append(StateSnapshot("GRID_01", datetime.datetime(2026, 6, 1), 10.0, 32.0, 22.0, 1.0))
        history.append(StateSnapshot("GRID_01", datetime.datetime(2026, 6, 15), 25.0, 30.0, 20.0, 1.0))
        
        # Create snap outside June
        history.append(StateSnapshot("GRID_01", datetime.datetime(2026, 5, 28), 50.0, 28.0, 18.0, 1.0))

        target_date = datetime.date(2026, 6, 25)
        monthly_rain, monthly_temp = self.engineer.compute_monthly_metrics(history, target_date)
        
        # In June: 10 + 25 = 35 total rainfall
        self.assertEqual(monthly_rain, 35.0)
        # Average max temp: (32 + 30) / 2 = 31
        self.assertEqual(monthly_temp, 31.0)

    def test_compute_heatwave_index(self):
        """Verify heatwave index consecutive hot days counting."""
        history = []
        # Days 1 to 5: below 40
        for i in range(5):
            d = datetime.datetime(2026, 6, 1) + datetime.timedelta(days=i)
            history.append(StateSnapshot("GRID_01", d, 0.0, 35.0, 25.0, 1.0))
            
        # Days 6 to 9: 42 (4 consecutive days)
        for i in range(4):
            d = datetime.datetime(2026, 6, 6) + datetime.timedelta(days=i)
            history.append(StateSnapshot("GRID_01", d, 0.0, 42.0, 28.0, 2.0))
            
        # Day 10: drop to 38
        history.append(StateSnapshot("GRID_01", datetime.datetime(2026, 6, 10), 0.0, 38.0, 26.0, 1.0))
        
        # Days 11 to 12: 43 (2 consecutive days)
        for i in range(2):
            d = datetime.datetime(2026, 6, 11) + datetime.timedelta(days=i)
            history.append(StateSnapshot("GRID_01", d, 0.0, 43.0, 29.0, 2.0))

        index = self.engineer.compute_heatwave_index(history)
        # Max consecutive days >= 40 should be 4
        self.assertEqual(index, 4)

    def test_compute_drought_index(self):
        """Verify drought index mapping calculations."""
        # Deficit case
        self.assertEqual(self.engineer.compute_drought_index(0.0), 1.0)
        self.assertEqual(self.engineer.compute_drought_index(5.0), 0.5)
        self.assertEqual(self.engineer.compute_drought_index(10.0), 0.0)
        # Bounded by 0
        self.assertEqual(self.engineer.compute_drought_index(15.0), 0.0)

    def test_compute_anomaly_score(self):
        """Verify climate anomaly scoring deviations logic."""
        # Case with zero deviation
        score_zero = self.engineer.compute_anomaly_score(self.snap_today, 15.0, 34.0)
        self.assertEqual(score_zero, 0.0)

        # Case with deviation: max_temp = 34, temp_30d = 31 (dev = 3.0), rainfall = 15, rain_30d = 0 (dev = 15.0)
        # Score = (3/3) + (15/15) = 2.0
        score_dev = self.engineer.compute_anomaly_score(self.snap_today, 0.0, 31.0)
        self.assertEqual(score_dev, 2.0)

    def test_engineer_grid_features(self):
        """Verify that engineer_grid_features resolves and returns all 15 features."""
        history = [self.snap_today]
        feats = self.engineer.engineer_grid_features(self.snap_today, history)
        
        # Check coordinates and features
        self.assertEqual(feats["grid_id"], "GRID_01")
        self.assertEqual(feats["date"], "2026-06-25")
        self.assertEqual(feats["temperature_range"], 10.0) # 34.0 - 24.0
        self.assertEqual(feats["month"], 6)
        self.assertEqual(feats["day_of_year"], 176) # June 25 2026 is day 176
        self.assertIn("season", feats)
        self.assertIn("rainfall_trend", feats)
        self.assertIn("temperature_trend", feats)
        self.assertIn("drought_index", feats)
        self.assertIn("heatwave_index", feats)
        self.assertIn("climate_anomaly", feats)

    @patch("pandas.DataFrame.to_csv")
    def test_generate_features_csv(self, mock_to_csv):
        """Verify pipeline execution generates the tabular CSV output."""
        snap = StateSnapshot("GRID_01", datetime.datetime(2026, 6, 25, 12, 0, 0), 10.0, 32.0, 22.0, 1.0)
        self.mock_repo.get_latest_state.return_value = [snap]
        self.mock_repo.get_historical_state.return_value = [snap]

        test_date = datetime.date(2026, 6, 25)
        path = self.engineer.generate_features_csv(test_date, "test_features.csv")
        
        self.assertEqual(path, "test_features.csv")
        mock_to_csv.assert_called_once_with("test_features.csv", index=False)


if __name__ == "__main__":
    unittest.main()
