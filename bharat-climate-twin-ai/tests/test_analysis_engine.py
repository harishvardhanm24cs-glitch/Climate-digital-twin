import os
import sys
import shutil
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.query_engine import TwinQueryEngine

from module3_analysis.backend.analysis_statistics import ClimateStatisticsCalculator
from module3_analysis.backend.trend_analysis import TrendAnalyzer
from module3_analysis.backend.regional_analysis import RegionalAnalyzer
from module3_analysis.backend.seasonal_analysis import SeasonalAnalyzer
from module3_analysis.backend.analysis_engine import ClimateAnalysisEngine

NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = datetime.date.today()


class TestClimateAnalysisEngine(unittest.TestCase):
    def setUp(self):
        # 1. Setup Query Engine
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.grid_repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)", "Trichy"))
        
        self.timeline_manager = TimelineManager(self.state_manager, self.state_repo, "state_history/test_analysis")
        self.query_engine = TwinQueryEngine(self.state_manager, self.timeline_manager, self.grid_repo)
        
        # Seed cache states
        self.baseline = [
            StateSnapshot("TN_0800_7600", NOW, 12.0, 32.0, 24.0, 0.9, "CURRENT"),
            StateSnapshot("TN_1100_7800", NOW, 40.0, 38.0, 26.0, 2.5, "WARNING"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.baseline}
        
        self.engine = ClimateAnalysisEngine(self.query_engine)

    def tearDown(self):
        # Clean up files created during runs
        for filename in ["analysis_report.json", "regional_statistics.json", "seasonal_statistics.json", "trend_statistics.json", "analysis_summary.json"]:
            for path in [os.path.join("module3_analysis/data", filename), os.path.join("reports", filename)]:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass

    # ─────────────────────────────────────────────
    # ClimateStatisticsCalculator Tests
    # ─────────────────────────────────────────────

    def test_statistics_calculator(self):
        vals = [10.0, 20.0, 30.0, 40.0]
        self.assertEqual(ClimateStatisticsCalculator.calculate_mean(vals), 25.0)
        self.assertEqual(ClimateStatisticsCalculator.calculate_median(vals), 25.0)
        self.assertEqual(ClimateStatisticsCalculator.calculate_max(vals), 40.0)
        self.assertEqual(ClimateStatisticsCalculator.calculate_min(vals), 10.0)
        self.assertEqual(ClimateStatisticsCalculator.calculate_variance(vals), 166.6667)
        self.assertEqual(ClimateStatisticsCalculator.calculate_std_dev(vals), 12.9099)

    # ─────────────────────────────────────────────
    # TrendAnalyzer Tests
    # ─────────────────────────────────────────────

    def test_trend_analyzer_stable(self):
        vals = [32.0, 32.0, 32.1, 32.0]
        res = TrendAnalyzer.analyze_sequence_trend(vals)
        self.assertEqual(res["direction"], "STABLE")
        self.assertAlmostEqual(res["slope"], 0.01, places=2)

    def test_trend_analyzer_increasing(self):
        vals = [30.0, 31.0, 32.0, 33.0]
        res = TrendAnalyzer.analyze_sequence_trend(vals)
        self.assertEqual(res["direction"], "INCREASING")
        self.assertEqual(res["slope"], 1.0)

    # ─────────────────────────────────────────────
    # RegionalAnalyzer Tests
    # ─────────────────────────────────────────────

    def test_regional_analyzer_grouping(self):
        analyzer = RegionalAnalyzer(self.grid_repo)
        report = analyzer.analyze_districts(self.baseline)
        self.assertIn("Kanyakumari", report)
        self.assertIn("Trichy", report)
        self.assertEqual(report["Kanyakumari"]["cell_count"], 1)
        self.assertEqual(report["Trichy"]["temperature"]["mean"], 38.0)

    def test_regional_analyzer_ranking(self):
        analyzer = RegionalAnalyzer(self.grid_repo)
        report = analyzer.analyze_districts(self.baseline)
        rankings = analyzer.rank_districts(report)
        self.assertEqual(rankings["temperature_ranking"][0]["district"], "Trichy")
        self.assertEqual(rankings["rainfall_ranking"][0]["district"], "Trichy")

    # ─────────────────────────────────────────────
    # SeasonalAnalyzer Tests
    # ─────────────────────────────────────────────

    def test_seasonal_analyzer(self):
        analyzer = SeasonalAnalyzer()
        history = [
            StateSnapshot("TN_0800_7600", datetime.datetime(2026, 1, 15, tzinfo=datetime.timezone.utc), 5.0, 28.0, 20.0, 0.5, "CURRENT"), # Winter
            StateSnapshot("TN_0800_7600", datetime.datetime(2026, 6, 15, tzinfo=datetime.timezone.utc), 25.0, 34.0, 25.0, 1.2, "CURRENT"), # Monsoon
        ]
        report = analyzer.analyze_seasons(history)
        self.assertIn("Winter", report)
        self.assertIn("Monsoon", report)
        self.assertEqual(report["Winter"]["temperature"]["mean"], 28.0)

    # ─────────────────────────────────────────────
    # ClimateAnalysisEngine Tests
    # ─────────────────────────────────────────────

    def test_full_analysis_pipeline(self):
        res = self.engine.run_full_analysis()
        self.assertEqual(res["status"], "SUCCESS")
        
        # Verify output reports exist on disk
        self.assertTrue(os.path.exists("reports/analysis_report.json"))
        self.assertTrue(os.path.exists("reports/regional_statistics.json"))
        self.assertTrue(os.path.exists("reports/seasonal_statistics.json"))
        self.assertTrue(os.path.exists("reports/trend_statistics.json"))
        self.assertTrue(os.path.exists("reports/analysis_summary.json"))


if __name__ == "__main__":
    unittest.main()
