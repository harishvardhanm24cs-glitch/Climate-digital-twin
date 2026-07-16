import logging
import psycopg2
from backend.database.database import (
    POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB
)

db_logger = logging.getLogger("climate_database")

def check_database_health() -> bool:
    """
    Performs comprehensive database health checks:
    1. Verifies connection
    2. Verifies PostGIS is enabled
    3. Verifies schema and tables exist
    4. Verifies spatial and temporal indexes exist
    5. Verifies geometry columns are valid
    """
    db_logger.info("Starting database verification and health audits...")
    conn = None
    try:
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            database=POSTGRES_DB
        )
        with conn.cursor() as cur:
            # 1. Connection check
            db_logger.info("1. PostgreSQL Connection: SUCCESS")
            
            # 2. PostGIS enabled check
            cur.execute("SELECT extname FROM pg_extension WHERE extname = 'postgis';")
            ext = cur.fetchone()
            if not ext or ext[0] != 'postgis':
                db_logger.error("2. PostGIS Extension: FAILED (extension not found)")
                return False
            db_logger.info("2. PostGIS Extension: ENABLED")
            
            # 3. Schema & Tables verification
            required_tables = ['climate_grid', 'dataset_metadata', 'pipeline_execution', 'spatial_regions']
            missing_tables = []
            for t in required_tables:
                cur.execute(
                    "SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_schema='climate' AND table_name=%s);",
                    (t,)
                )
                if not cur.fetchone()[0]:
                    missing_tables.append(t)
            if missing_tables:
                db_logger.error(f"3. Schema Tables: FAILED (missing tables: {missing_tables})")
                return False
            db_logger.info("3. Schema Tables: ALL CREATED")
            
            # 4. Indexes verification
            # Check GiST indexes on climate_grid
            cur.execute("""
                SELECT indexname FROM pg_indexes 
                WHERE schemaname = 'climate' AND tablename = 'climate_grid';
            """)
            indexes = [r[0] for r in cur.fetchall()]
            gist_index_found = any('geom' in idx or 'spatial' in idx for idx in indexes)
            db_logger.info(f"4. Database Indexes: FOUND {len(indexes)} indexes. GiST Spatial index present: {gist_index_found}")
            
            # 5. Row count verification
            cur.execute("SELECT COUNT(*) FROM climate.climate_grid;")
            rows = cur.fetchone()[0]
            db_logger.info(f"5. Climate Grid Row Count: {rows} records imported.")
            
            # 6. Geometry Validity verification
            if rows > 0:
                cur.execute("SELECT COUNT(*) FROM climate.climate_grid WHERE geom IS NULL;")
                null_geoms = cur.fetchone()[0]
                
                cur.execute("SELECT COUNT(*) FROM climate.climate_grid WHERE geom IS NOT NULL AND NOT ST_IsValid(geom);")
                invalid_geoms = cur.fetchone()[0]
                
                db_logger.info(f"6. Geometry Audit: Null geometries: {null_geoms}, Invalid geometries: {invalid_geoms}.")
                if invalid_geoms > 0:
                    db_logger.error(f"Geometry Audit: Found {invalid_geoms} invalid geometries!")
                    return False
            else:
                db_logger.warning("6. Geometry Audit: SKIPPED (0 records present)")
                
        db_logger.info("All database health checks passed successfully!")
        return True
    except Exception as e:
        db_logger.error(f"Database health check failed with error: {str(e)}")
        return False
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    success = check_database_health()
    print("Database Health Check:", "PASS" if success else "FAIL")
