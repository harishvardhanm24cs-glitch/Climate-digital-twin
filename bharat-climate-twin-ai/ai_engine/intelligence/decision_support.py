from typing import Dict, Any, List, Optional

class DecisionSupportEngine:
    """
    Decision Support Engine (Phase 2C.10).
    Final operational intelligence layer generating domain advisories across:
    1. Potential Flood Risk
    2. Suggested Reservoir Monitoring
    3. Agriculture Advisory
    
    All recommendations are strictly labeled as either 'rule-based' or 'model-based'.
    """
    
    def generate_recommendations(
        self,
        features: Dict[str, Any],
        predicted_rain: float,
        predicted_max_temp: float,
        predicted_min_temp: float,
        anomalies: List[Dict[str, Any]],
        horizon_days: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Translates climate forecasts and detected anomalies into actionable labeled advisories.
        Returns a list of Recommendation dictionaries.
        """
        recommendations: List[Dict[str, Any]] = []
        anomaly_types = [a["anomaly_type"] for a in anomalies]
        risk_score = float(features.get("risk_score", 1.0))

        # -------------------------------------------------------------------------
        # 1. Potential Flood Risk Category
        # -------------------------------------------------------------------------
        if predicted_rain >= 80.0 or "Extreme Rainfall" in anomaly_types:
            recommendations.append({
                "category": "Potential Flood Risk",
                "title": "Severe Inundation & Flash Flood Threat",
                "recommendation": f"HIGH RISK: Predicted heavy rainfall ({predicted_rain} mm) will trigger acute surface runoff. Prepare urban stormwater evacuation in low-lying sectors.",
                "source_type": "model-based",
                "priority": "CRITICAL"
            })
        elif predicted_rain >= 35.0 or risk_score >= 2.5:
            recommendations.append({
                "category": "Potential Flood Risk",
                "title": "Moderate Runoff Accumulation",
                "recommendation": f"MODERATE RISK: Expected precipitation ({predicted_rain} mm) on current soil saturation levels may cause localized waterlogging in poorly drained basins.",
                "source_type": "rule-based",
                "priority": "MEDIUM"
            })
        else:
            recommendations.append({
                "category": "Potential Flood Risk",
                "title": "Low Hydrological Flood Threat",
                "recommendation": "LOW RISK: Normal river discharge and minimal inundation threat across catchment basins over forecast horizon.",
                "source_type": "rule-based",
                "priority": "LOW"
            })

        # -------------------------------------------------------------------------
        # 2. Suggested Reservoir Monitoring Category
        # -------------------------------------------------------------------------
        if predicted_rain >= 60.0 or "Extreme Rainfall" in anomaly_types:
            recommendations.append({
                "category": "Suggested Reservoir Monitoring",
                "title": "Controlled Spillway Outflow Directive",
                "recommendation": "MODEL DIRECTIVE: Initiate proactive controlled release of 15% reservoir storage capacity ahead of heavy catchment inflow surge.",
                "source_type": "model-based",
                "priority": "HIGH"
            })
        elif "Rainfall Deficit" in anomaly_types or "Long Dry Spell" in anomaly_types:
            recommendations.append({
                "category": "Suggested Reservoir Monitoring",
                "title": "Storage Conservation & Sluice Gate Lockdown",
                "recommendation": "RULE DIRECTIVE: Enforce strict storage conservation. Limit municipal non-essential extraction and audit canal seepage losses.",
                "source_type": "rule-based",
                "priority": "HIGH"
            })
        else:
            recommendations.append({
                "category": "Suggested Reservoir Monitoring",
                "title": "Standard Hydrometric Telemetry Logging",
                "recommendation": "RULE DIRECTIVE: Maintain routine hourly water level telemetry logging and monitor inflow-outflow equilibrium.",
                "source_type": "rule-based",
                "priority": "LOW"
            })

        # -------------------------------------------------------------------------
        # 3. Agriculture Advisory Category
        # -------------------------------------------------------------------------
        if "Heatwave" in anomaly_types or predicted_max_temp >= 38.0:
            recommendations.append({
                "category": "Agriculture Advisory",
                "title": "Thermal Crop Stress Mitigation",
                "recommendation": "AGRI ADVISORY: Apply frequent light evening irrigation or micro-sprinklers to shield standing crops from acute canopy thermal dehydration.",
                "source_type": "rule-based",
                "priority": "HIGH"
            })
        elif predicted_rain >= 40.0:
            recommendations.append({
                "category": "Agriculture Advisory",
                "title": "Postpone Agrochemical Application & Clear Drainage",
                "recommendation": "AGRI ADVISORY: Suspend fertilizer spraying and agrochemical applications to prevent chemical wash-off. Ensure field drainage channels are clear.",
                "source_type": "model-based",
                "priority": "MEDIUM"
            })
        elif "Rainfall Deficit" in anomaly_types or "Long Dry Spell" in anomaly_types:
            recommendations.append({
                "category": "Agriculture Advisory",
                "title": "Moisture Conservation & Mulching Directive",
                "recommendation": "AGRI ADVISORY: Adopt organic straw mulching to retain root zone soil moisture. Prioritize drip irrigation systems for horticulture crops.",
                "source_type": "rule-based",
                "priority": "MEDIUM"
            })
        else:
            recommendations.append({
                "category": "Agriculture Advisory",
                "title": "Optimal Favorable Agricultural Window",
                "recommendation": "AGRI ADVISORY: Climatic parameters remain highly favorable for routine field preparation, sowing, and fertilizer top-dressing.",
                "source_type": "rule-based",
                "priority": "LOW"
            })

        return recommendations
