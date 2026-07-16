import os
import sys
import unittest
from datetime import date
from sqlalchemy.orm import sessionmaker
from sqlalchemy import func

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database.database import engine, verify_connection_with_retry, SessionLocal
from backend.database.models import ClimateGrid, DatasetMetadata, PipelineExecution, SpatialRegions
from backend.database.importer import init_database_schema, generate_grid_id
from backend.database.repository import ClimateGridRepository
from backend.database.service import ClimateQueryService
from backend.database.database_health import check_database_health

class TestDatabaseIntegration(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Ensure database and schemas are initialized
        init_database_schema()

    def setUp(self):
        # Establish connection and begin transaction
        self.connection = engine.connect()
        self.transaction = self.connection.begin()
        # Bind session to the transaction
        self.session = SessionLocal(bind=self.connection)
        
        # Repositories and Services
        self.repo = ClimateGridRepository(self.session)
        self.service = ClimateQueryService(self.session)

    def tearDown(self):
        # Roll back transaction to maintain database cleanliness
        self.session.close()
        self.transaction.rollback()
        self.connection.close()

    def test_database_connection(self):
        """Verify database connection with retry wrapper."""
        self.assertTrue(verify_connection_with_retry(retries=1))

    def test_database_health_check(self):
        """Verify database health verifier reports SUCCESS."""
        self.assertTrue(check_database_health())

    def test_insert_and_retrieve_observation(self):
        """Verify insertion and chronological retrieval of climate observations."""
        test_obs = ClimateGrid(
            grid_id="TEST_GRID_001",
            observation_date=date(2026, 6, 1),
            latitude=13.0,
            longitude=80.0,
            rainfall=15.5,
            max_temperature=32.0,
            min_temperature=24.0,
            temperature_range=8.0,
            rainfall_7day_avg=15.5,
            rainfall_30day_avg=15.5,
            temperature_7day_avg=28.0,
            temperature_30day_avg=28.0,
            heatwave_indicator=False,
            drought_indicator=False,
            risk_score=1.2,
            geom="SRID=4326;POINT(80.0 13.0)"
        )
        self.session.add(test_obs)
        self.session.commit()

        # Retrieve using repository
        records = self.repo.get_grid_by_id("TEST_GRID_001")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].rainfall, 15.5)
        self.assertEqual(records[0].latitude, 13.0)

    def test_spatial_proximity_query(self):
        """Verify PostGIS point-proximity radius search."""
        # Insert Chennai point (13.08, 80.27) and a far away point
        chennai = ClimateGrid(
            grid_id="CHENNAI_GRID",
            observation_date=date(2026, 6, 1),
            latitude=13.08,
            longitude=80.27,
            geom="SRID=4326;POINT(80.27 13.08)"
        )
        mumbai = ClimateGrid(
            grid_id="MUMBAI_GRID",
            observation_date=date(2026, 6, 1),
            latitude=19.07,
            longitude=72.87,
            geom="SRID=4326;POINT(72.87 19.07)"
        )
        self.session.add_all([chennai, mumbai])
        self.session.commit()

        # Query within 50km of Chennai (13.08, 80.27)
        results = self.service.search_nearby_grids(13.08, 80.27, 50.0)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].grid_id, "CHENNAI_GRID")

    def test_spatial_bbox_query(self):
        """Verify PostGIS bounding box envelope search."""
        cell = ClimateGrid(
            grid_id="BBOX_CELL",
            observation_date=date(2026, 6, 1),
            latitude=12.9,
            longitude=80.1,
            geom="SRID=4326;POINT(80.1 12.9)"
        )
        self.session.add(cell)
        self.session.commit()

        # Query box containing 12.9, 80.1
        results = self.service.search_bbox_grids(12.5, 13.5, 79.5, 80.5)
        self.assertTrue(len(results) >= 1)
        self.assertTrue(any(r.grid_id == "BBOX_CELL" for r in results))

if __name__ == "__main__":
    unittest.main()
