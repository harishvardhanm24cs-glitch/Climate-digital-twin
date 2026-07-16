// Climate Digital Twin - Simulation Engine
// Models temperature anomalies, CO2 PPM, sea level rise, and ecological feedback tipping points.

export type ScenarioType = 'SSP1' | 'SSP2' | 'SSP5';

export interface PolicyInterventions {
  fossilPhaseOutYear: number; // 2025 - 2100
  reforestationRate: number; // 0 - 100%
  renewableShare: number;    // 0 - 100%
}

export interface SimulationResults {
  year: number;
  co2Ppm: number;
  tempAnomaly: number;
  seaLevelRiseCm: number;
  albedoFeedbackPct: number; // Arctic sea ice loss %
  amazonHealthPct: number;   // Amazon rainforest health %
  permafrostMethaneReleaseGt: number; // Gt of CO2e released
  extremeWeatherMultiplier: number;
  carbonBudgetGtLeft: number;
  isTippingPointTriggered: {
    arcticIceFree: boolean;
    amazonCollapse: boolean;
    permafrostMelt: boolean;
  };
}

// Baseline historical values (2020)
const BASE_YEAR = 2020;
const BASE_CO2 = 412.5;
const BASE_TEMP_ANOMALY = 1.15;
const BASE_SEA_LEVEL = 0; // Relative to 2020 in cm
const INITIAL_CARBON_BUDGET = 500; // Gt CO2 remaining for 1.5C

// Annual emissions growth rate under standard scenarios
const getBaseEmissionRate = (year: number, scenario: ScenarioType): number => {
  switch (scenario) {
    case 'SSP1': // High mitigation
      if (year < 2040) return 40 * (1 - (year - BASE_YEAR) / 20); // Steady decline to 0 by 2040
      return -5 * Math.min(1, (year - 2040) / 30); // Net negative emissions
    case 'SSP2': // Middle of the road
      if (year < 2050) return 40 + 0.3 * (year - BASE_YEAR); // Slow growth to peak
      return 49 * (1 - (year - 2050) / 50); // Steady decline after 2050
    case 'SSP5': // High fossil fuel usage
      return 40 + 1.2 * (year - BASE_YEAR); // High emissions growth
  }
};

export const runClimateSimulation = (
  scenario: ScenarioType,
  policy: PolicyInterventions
): SimulationResults[] => {
  const results: SimulationResults[] = [];

  // State trackers
  let currentCo2 = BASE_CO2;
  let currentTempAnomaly = BASE_TEMP_ANOMALY;
  let currentSeaLevel = BASE_SEA_LEVEL;
  let currentCarbonBudget = INITIAL_CARBON_BUDGET;
  let cumulativePermafrostMethane = 0;
  let amazonHealth = 100;
  let isAmazonCollapsing = false;

  for (let year = 2020; year <= 2100; year++) {
    const yearsElapsed = year - BASE_YEAR;

    // 1. Calculate Policy Interventions impact factor (0 to 1)
    // Earlier fossil phase-out reduces base emissions
    const phaseOutFactor = Math.max(0, Math.min(1, (policy.fossilPhaseOutYear - year) / 50));
    // Reforestation increases natural carbon absorption (max -8 Gt per year)
    const reforestationAbsorption = 8 * (policy.reforestationRate / 100);
    // Renewables offset fossil fuel emission intensity
    const renewableOffset = 15 * (policy.renewableShare / 100) * (year >= 2030 ? 1 : (year - 2020) / 10);

    // 2. Base Emissions calculation
    let baseEmissions = getBaseEmissionRate(year, scenario);
    // Apply policy modifications
    if (year >= 2025) {
      // Scale down base emissions depending on policy
      const policyMultiplier = Math.max(0.1, phaseOutFactor * (1 - policy.renewableShare / 150));
      baseEmissions = baseEmissions * policyMultiplier - reforestationAbsorption;
      // Cap at double renewable offset reduction
      baseEmissions = Math.max(-10, baseEmissions - renewableOffset * 0.2);
    }

    // 3. Carbon budget exhaustion
    if (year > BASE_YEAR) {
      currentCarbonBudget = Math.max(0, currentCarbonBudget - Math.max(0, baseEmissions));
    }

    // 4. Feedback Loop 1: Permafrost Methane Release (Tipping point trigger > 1.8°C)
    let permafrostRelease = 0;
    if (currentTempAnomaly > 1.8) {
      // Releases CO2e equivalent to +0.8 Gt/yr per 0.1C above 1.8C
      permafrostRelease = (currentTempAnomaly - 1.8) * 8;
      cumulativePermafrostMethane += permafrostRelease;
    }

    // 5. Feedback Loop 2: Amazon Rainforest Dieback (Tipping point trigger > 2.3°C)
    if (currentTempAnomaly > 2.3) {
      isAmazonCollapsing = true;
    }
    
    if (isAmazonCollapsing && amazonHealth > 10) {
      // Degrades 1.5% annually, releasing locked CO2
      amazonHealth = Math.max(10, amazonHealth - 1.5);
      // Amazon releases 3 Gt CO2/yr when collapsing
      baseEmissions += 3;
    } else if (!isAmazonCollapsing && policy.reforestationRate > 30) {
      // Regrowth/healing under positive policy
      amazonHealth = Math.min(100, amazonHealth + 0.1 * (policy.reforestationRate / 100));
    }

    // 6. Total Net CO2 added to atmosphere (approx 1 Gt = 0.13 ppm, accounting for land/ocean sink)
    const netEmissions = baseEmissions + permafrostRelease;
    const ppmIncrease = netEmissions * 0.128; // Standard emissions-to-ppm factor (roughly 47% stays in atmosphere)
    
    if (year > BASE_YEAR) {
      currentCo2 = Math.max(380, currentCo2 + ppmIncrease);
    }

    // 7. Temperature calculation based on logarithmic CO2 forcing
    // Double CO2 yields ~3.0°C sensitivity + Feedback Loop 3 (Albedo)
    const co2Forcing = 3.0 * Math.log2(currentCo2 / 280); // 280 is pre-industrial baseline

    // Feedback Loop 3: Albedo Feedback (Arctic sea ice melt)
    // Melts linearly with temperature. 100% melted (ice-free) around 2.2C anomaly
    const iceLossPct = Math.max(0, Math.min(100, (currentTempAnomaly / 2.2) * 100));
    const albedoWarmingMultiplier = 1 + (iceLossPct / 100) * 0.22; // up to 22% additional heating

    const targetTempAnomaly = co2Forcing * albedoWarmingMultiplier;
    
    // Smooth temperature changes over time due to thermal inertia of oceans
    currentTempAnomaly = currentTempAnomaly + (targetTempAnomaly - currentTempAnomaly) * 0.15;

    // 8. Sea Level Rise: thermal expansion + ice sheet melt
    // Roughly 0.6cm per year per degree anomaly, plus acceleration over time
    if (year > BASE_YEAR) {
      const annualSLR = currentTempAnomaly * 0.58 + (yearsElapsed * 0.005);
      currentSeaLevel += annualSLR;
    }

    // 9. Extreme Weather Probability Multiplier
    // Exponential increase based on anomaly
    const extremeMultiplier = 1 + Math.pow(Math.max(0, currentTempAnomaly), 2.2);

    results.push({
      year,
      co2Ppm: Math.round(currentCo2 * 10) / 10,
      tempAnomaly: Math.round(currentTempAnomaly * 100) / 100,
      seaLevelRiseCm: Math.round(currentSeaLevel * 10) / 10,
      albedoFeedbackPct: Math.round(iceLossPct),
      amazonHealthPct: Math.round(amazonHealth),
      permafrostMethaneReleaseGt: Math.round(cumulativePermafrostMethane * 10) / 10,
      extremeWeatherMultiplier: Math.round(extremeMultiplier * 10) / 10,
      carbonBudgetGtLeft: Math.round(currentCarbonBudget),
      isTippingPointTriggered: {
        arcticIceFree: iceLossPct >= 95,
        amazonCollapse: isAmazonCollapsing,
        permafrostMelt: currentTempAnomaly > 1.8,
      },
    });
  }

  return results;
};

// Mock data for regional coordinates to trigger twin visualizations
export interface RegionalHotspot {
  id: string;
  name: string;
  lat: number;
  lng: number;
  description: string;
  criticalTemp: number;
  metricLabel: string;
  getValue: (res: SimulationResults) => string;
  status: (res: SimulationResults) => 'green' | 'amber' | 'red';
}

export const regionalHotspots: RegionalHotspot[] = [
  {
    id: 'amazon',
    name: 'Amazon Basin',
    lat: -3.46,
    lng: -62.21,
    description: 'Vulnerable to dieback, converting from carbon sink to savanna.',
    criticalTemp: 2.3,
    metricLabel: 'Forest Health',
    getValue: (res) => `${res.amazonHealthPct}%`,
    status: (res) => (res.amazonHealthPct > 75 ? 'green' : res.amazonHealthPct > 40 ? 'amber' : 'red'),
  },
  {
    id: 'arctic',
    name: 'Arctic Circle',
    lat: 75,
    lng: 0,
    description: 'Losing reflective sea ice, accelerating global warming (Albedo effect).',
    criticalTemp: 2.0,
    metricLabel: 'Sea Ice Cover',
    getValue: (res) => `${100 - res.albedoFeedbackPct}%`,
    status: (res) => (res.albedoFeedbackPct < 30 ? 'green' : res.albedoFeedbackPct < 85 ? 'amber' : 'red'),
  },
  {
    id: 'siberia',
    name: 'Siberian Permafrost',
    lat: 65,
    lng: 120,
    description: 'Thawing ground releasing massive quantities of methane gas.',
    criticalTemp: 1.8,
    metricLabel: 'Methane Released',
    getValue: (res) => `${res.permafrostMethaneReleaseGt} Gt CO2e`,
    status: (res) => (res.tempAnomaly < 1.8 ? 'green' : res.permafrostMethaneReleaseGt < 100 ? 'amber' : 'red'),
  },
  {
    id: 'venice',
    name: 'Venice Lagoon',
    lat: 45.44,
    lng: 12.31,
    description: 'Low-lying historic city facing severe flooding risks from sea level rise.',
    criticalTemp: 1.5,
    metricLabel: 'Sea Level Rise',
    getValue: (res) => `+${res.seaLevelRiseCm} cm`,
    status: (res) => (res.seaLevelRiseCm < 15 ? 'green' : res.seaLevelRiseCm < 45 ? 'amber' : 'red'),
  },
];
