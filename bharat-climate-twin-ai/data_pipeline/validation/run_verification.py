import os
import sys
import json
import datetime
import logging
from typing import Dict, Any

# Setup project path imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from data_pipeline.validation.verification_engine import ClimateDatasetVerifier
from data_pipeline.monitoring.logger import setup_logger

logger = logging.getLogger("climate_data_pipeline")

def build_markdown_content(report: Dict[str, Any]) -> str:
    """
    Builds a beautifully styled Markdown report for the dataset verification stage.
    """
    timestamp = report.get("timestamp", datetime.datetime.utcnow().isoformat() + "Z")
    overall_status = report.get("overall_status", "UNKNOWN")
    
    status_color = "🟢 PASS" if overall_status == "PASS" else "🔴 FAIL"
    alert_type = "NOTE" if overall_status == "PASS" else "WARNING"
    alert_msg = "All critical data integrity, coordinates bounds, physical ranges, and spatial mapping tests have passed." if overall_status == "PASS" else "One or more critical validation tests failed. Please review the tables below."

    md = []
    md.append("# Climate Dataset Verification Report\n")
    md.append(f"> [!{alert_type}]")
    md.append(f"> **Overall Status**: {status_color}")
    md.append(f"> **Timestamp**: {timestamp}")
    md.append(f"> {alert_msg}\n")

    md.append("## 1. Executive Summary Table\n")
    md.append("| Dataset File | Total Records | Health Score | Status |")
    md.append("| :--- | :--- | :--- | :--- |")
    
    for name, r_data in report.get("datasets", {}).items():
        score = r_data.get("health_score", 0.0)
        status = "🟢 PASS" if r_data.get("status") == "PASS" else "🔴 FAIL"
        md.append(f"| `{name}` | {r_data.get('record_count', 0):,} | {score:.4f}% | {status} |")
    
    md.append("\n---\n")

    # Details for climate_master.csv
    master_rep = report.get("datasets", {}).get("climate_master.csv", {})
    if master_rep:
        md.append("## 2. Diagnostics: `climate_master.csv`\n")
        md.append(f"*   **File Path**: `{master_rep.get('file_path')}`")
        md.append(f"*   **Total Records**: {master_rep.get('record_count', 0):,}")
        md.append(f"*   **Health Score**: **{master_rep.get('health_score', 0.0):.4f}%**\n")
        
        md.append("### Individual Checks Status")
        md.append("| Check Category | Status | Details |")
        md.append("| :--- | :--- | :--- |")
        for check_name, check_data in master_rep.get("checks", {}).items():
            chk_status = "🟢 PASS" if check_data.get("status") == "PASS" else "🔴 FAIL"
            md.append(f"| **{check_name.replace('_', ' ').title()}** | {chk_status} | {check_data.get('details', '')} |")
        
        # Missing values sub-table
        mv_data = master_rep.get("checks", {}).get("missing_values", {})
        if mv_data and "counts" in mv_data:
            md.append("\n**Missing Values Break-down**:")
            md.append("| Column | Null Count | Null Percentage |")
            md.append("| :--- | :--- | :--- |")
            for col, count in mv_data["counts"].items():
                pct = mv_data["percentages"].get(col, 0.0)
                md.append(f"| `{col}` | {count:,} | {pct:.4f}% |")
        md.append("\n---\n")

    # Details for tamil_nadu_climate_grid.csv
    tn_rep = report.get("datasets", {}).get("tamil_nadu_climate_grid.csv", {})
    if tn_rep:
        md.append("## 3. Diagnostics: `tamil_nadu_climate_grid.csv`\n")
        md.append(f"*   **File Path**: `{tn_rep.get('file_path')}`")
        md.append(f"*   **Total Records**: {tn_rep.get('record_count', 0):,}")
        md.append(f"*   **Health Score**: **{tn_rep.get('health_score', 0.0):.4f}%**\n")
        
        md.append("### Individual Checks Status")
        md.append("| Check Category | Status | Details |")
        md.append("| :--- | :--- | :--- |")
        for check_name, check_data in tn_rep.get("checks", {}).items():
            chk_status = "🟢 PASS" if check_data.get("status") == "PASS" else "🔴 FAIL"
            md.append(f"| **{check_name.replace('_', ' ').title()}** | {chk_status} | {check_data.get('details', '')} |")

        # Missing values sub-table
        mv_data = tn_rep.get("checks", {}).get("missing_values", {})
        if mv_data and "counts" in mv_data:
            md.append("\n**Missing Values Break-down**:")
            md.append("| Column | Null Count | Null Percentage |")
            md.append("| :--- | :--- | :--- |")
            for col, count in mv_data["counts"].items():
                pct = mv_data["percentages"].get(col, 0.0)
                md.append(f"| `{col}` | {count:,} | {pct:.4f}% |")

        # Grid ID mapping
        grid_data = tn_rep.get("checks", {}).get("grid_id_integrity", {})
        if grid_data and grid_data.get("inconsistent_mapping_grids"):
            md.append("\n> [!CAUTION]")
            md.append("> **Grid ID Mapping Integrity Failures**:")
            md.append(f"> The following grid cells map to multiple coordinates: {grid_data.get('inconsistent_mapping_grids')}")
        
        md.append("\n")

    return "\n".join(md)

def run_verification_pipeline() -> bool:
    """
    Loads master and spatial datasets, runs standard verifications, and outputs reports.
    """
    logger.info("Initializing Step 4.4: Climate Dataset Verification Pipeline")
    print("Starting Step 4.4: Climate Dataset Verification Pipeline...")
    
    # Paths
    processed_dir = os.path.join(PROJECT_ROOT, "data/processed")
    master_path = os.path.join(processed_dir, "climate_master.csv")
    tn_grid_path = os.path.join(processed_dir, "tamil_nadu_climate_grid.csv")
    
    verifier = ClimateDatasetVerifier()
    
    # 1. Verify master
    print("Verifying climate_master.csv...")
    master_report = verifier.verify_master_dataset(master_path)
    
    # 2. Verify TN grid
    print("Verifying tamil_nadu_climate_grid.csv...")
    tn_report = verifier.verify_tn_grid_dataset(tn_grid_path)
    
    # Compile consolidated report
    overall_status = "PASS"
    if master_report.get("status") == "FAIL" or tn_report.get("status") == "FAIL":
        overall_status = "FAIL"
        
    consolidated_report = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "overall_status": overall_status,
        "datasets": {
            "climate_master.csv": master_report,
            "tamil_nadu_climate_grid.csv": tn_report
        }
    }
    
    # Save reports in project root
    json_path = os.path.join(PROJECT_ROOT, "verification_report.json")
    md_path = os.path.join(PROJECT_ROOT, "verification_report.md")
    
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(consolidated_report, f, indent=4)
    print(f"JSON report written to: {json_path}")
    logger.info(f"JSON verification report written to: {json_path}")
    
    md_content = build_markdown_content(consolidated_report)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Markdown report written to: {md_path}")
    logger.info(f"Markdown verification report written to: {md_path}")
    
    # Output console banner
    print("=================================================================")
    print("Climate Dataset Verification Completed!")
    print(f"Overall Status: {overall_status}")
    print(f"Master Dataset Health: {master_report.get('health_score', 0.0):.4f}%")
    print(f"Tamil Nadu Grid Health: {tn_report.get('health_score', 0.0):.4f}%")
    print("=================================================================")
    
    return overall_status == "PASS"

if __name__ == "__main__":
    # Ensure logs folder exists
    os.makedirs(os.path.join(PROJECT_ROOT, "logs"), exist_ok=True)
    setup_logger("logs/pipeline.log")
    
    success = run_verification_pipeline()
    sys.exit(0 if success else 1)
