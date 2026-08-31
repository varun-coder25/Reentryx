const API_BASE = "http://localhost:8000";

export interface Mission {
  name: string;
  object: string;
  norad_id: string;
  cospar_id: string;
  event_date: string;
  altitude_km: number;
  velocity_kms: number;
  latitude_deg: number;
  longitude_deg: number;
  entry_angle_deg: number;
  heading_deg: number;
}

export interface TrajectoryPoint {
  time: number;
  altitude: number;
  velocity: number;
  latitude: number;
  longitude: number;
  flight_path_angle?: number;
  heading?: number;
  density?: number;
  gravity?: number;
  drag_acceleration?: number;
}

export interface Fragment {
  fragment_id: string;
  component_name: string;
  mass_kg: number;
  area_m2: number;
  drag_coefficient: number;
  impact?: boolean;
  status?: string;
  latitude?: number;
  longitude?: number;
  downrange_km?: number;
  impact_velocity_km_s?: number;
}

const mission: Mission = {
  name: "Falcon 9 R/B 62878 – February 19, 2025 Re-entry",
  object: "Falcon 9 R/B",
  norad_id: "62878",
  cospar_id: "2025-022Y",
  event_date: "19 February 2025",
  altitude_km: 85.247,
  velocity_kms: 7.481,
  latitude_deg: 53.17848,
  longitude_deg: -1.75813,
  entry_angle_deg: -2.8,
  heading_deg: 86.12,
};

const fragments: Fragment[] = [
  {
    fragment_id: "LOX_Tank",
    component_name: "LOX Tank",
    mass_kg: 900,
    area_m2: 8.0,
    drag_coefficient: 1.2,
    impact: true,
    status: "IMPACT",
    latitude: 53.1796,
    longitude: 3.2274,
    downrange_km: 129.1,
    impact_velocity_km_s: 0.0248,
  },
  {
    fragment_id: "RP_1_Fuel_Tank",
    component_name: "RP-1 Fuel Tank",
    mass_kg: 850,
    area_m2: 7.5,
    drag_coefficient: 1.2,
    impact: true,
    status: "IMPACT",
    latitude: 53.1796,
    longitude: 3.0958,
    downrange_km: 125.5,
    impact_velocity_km_s: 0.0241,
  },
  {
    fragment_id: "Merlin_Vacuum_Engine",
    component_name: "Merlin Vacuum Engine",
    mass_kg: 700,
    area_m2: 5.5,
    drag_coefficient: 1.2,
    impact: true,
    status: "IMPACT",
    latitude: 53.1798,
    longitude: 3.5254,
    downrange_km: 137.5,
    impact_velocity_km_s: 0.0265,
  },
  {
    fragment_id: "COPV___Pressure_Vessels",
    component_name: "COPV / Pressure Vessels",
    mass_kg: 250,
    area_m2: 3.0,
    drag_coefficient: 1.2,
    impact: true,
    status: "IMPACT",
    latitude: 53.1796,
    longitude: 3.1952,
    downrange_km: 128.2,
    impact_velocity_km_s: 0.0246,
  },
  {
    fragment_id: "Primary_Tank_Structure___Remaining_Hardware",
    component_name: "Primary Tank Structure / Remaining Hardware",
    mass_kg: 1200,
    area_m2: 12.0,
    drag_coefficient: 1.2,
    impact: false,
    status: "LOW VELOCITY",
  },
];

const impactLocations = fragments
  .filter((fragment) => fragment.impact)
  .map((fragment) => ({
    component: fragment.component_name,
    latitude: fragment.latitude!,
    longitude: fragment.longitude!,
    downrange_km: fragment.downrange_km!,
  }));

const trajectory: TrajectoryPoint[] = [
  {
    time: 0,
    altitude: 85247,
    velocity: 7481,
    latitude: 53.17848,
    longitude: -1.75813,
    flight_path_angle: -2.8,
    heading: 86.12,
  },
  {
    time: 2,
    altitude: 84997,
    velocity: 7470,
    latitude: 53.18723,
    longitude: -1.53811,
    flight_path_angle: -2.9,
    heading: 86.12,
  },
  {
    time: 18,
    altitude: 80000,
    velocity: 7393,
    latitude: 53.1785,
    longitude: -0.2541,
  },
  {
    time: 38,
    altitude: 70000,
    velocity: 6992,
    latitude: 53.1785,
    longitude: 2.4203,
  },
  {
    time: 80,
    altitude: 60000,
    velocity: 5963,
    latitude: 53.1785,
    longitude: 4.7524,
  },
  {
    time: 112,
    altitude: 50000,
    velocity: 4016,
    latitude: 53.1785,
    longitude: 6.5334,
  },
  {
    time: 128,
    altitude: 44517,
    velocity: 4714,
    latitude: 53.1785,
    longitude: 7.5862,
  },
];

const trajectoryValidation = {
  meanVelocityError: 0.583,
  maximumVelocityError: 2.267,
  meanGeographicTrackError: 443.32,
  maximumGeographicTrackError: 643.47,
  totalComparisons: 4503,
  validationStatus: "REDUCED-ORDER VALIDATION",
};

const geographicValidation = {
  meanError: 798.11,
  medianError: 799.55,
  bestError: 790.67,
  worstError: 802.68,
  publishedSolutions: 4,
};

const riskAssessment = [
  {
    component: "LOX Tank",
    location: "53.180, 3.227",
    risk: 0.235,
    level: "LOW",
  },
  {
    component: "RP-1 Fuel Tank",
    location: "53.180, 3.096",
    risk: 0.234,
    level: "LOW",
  },
  {
    component: "Merlin Vacuum Engine",
    location: "53.180, 3.525",
    risk: 0.218,
    level: "LOW",
  },
  {
    component: "COPV / Pressure Vessels",
    location: "53.180, 3.195",
    risk: 0.152,
    level: "LOW",
  },
];

const casualtyAssessment = {
  overallClassification: "MODERATE",
  maximumCasualtyRiskIndex: 23.53,
  approximatePopulationExposure: 353429,
  uniqueConsequenceAreaKm2: 706.86,
  components: [
    {
      component: "LOX Tank",
      latitude: 53.1796,
      longitude: 3.2274,
      populationClass: "HIGH",
      populationDensity: 500,
      consequenceRadiusKm: 15,
      consequenceAreaKm2: 706.86,
      exposedPopulation: 353429,
      casualtyRiskIndex: 23.53,
      classification: "MODERATE",
    },
    {
      component: "RP-1 Fuel Tank",
      latitude: 53.1796,
      longitude: 3.0958,
      populationClass: "HIGH",
      populationDensity: 500,
      consequenceRadiusKm: 14.58,
      consequenceAreaKm2: 667.59,
      exposedPopulation: 333794,
      casualtyRiskIndex: 23.36,
      classification: "MODERATE",
    },
    {
      component: "Merlin Vacuum Engine",
      latitude: 53.1798,
      longitude: 3.5254,
      populationClass: "HIGH",
      populationDensity: 500,
      consequenceRadiusKm: 11.73,
      consequenceAreaKm2: 431.97,
      exposedPopulation: 215984,
      casualtyRiskIndex: 21.77,
      classification: "MODERATE",
    },
    {
      component: "COPV / Pressure Vessels",
      latitude: 53.1796,
      longitude: 3.1952,
      populationClass: "HIGH",
      populationDensity: 500,
      consequenceRadiusKm: 4.47,
      consequenceAreaKm2: 62.83,
      exposedPopulation: 31416,
      casualtyRiskIndex: 15.16,
      classification: "MODERATE",
    },
  ],
};

export async function getMission(): Promise<Mission> {
  return mission;
}

export async function getTrajectory(): Promise<TrajectoryPoint[]> {
  return trajectory;
}

export async function getFragments(): Promise<Fragment[]> {
  return fragments;
}

export async function getImpactLocations() {
  return impactLocations;
}

export async function getTrajectoryValidation() {
  return trajectoryValidation;
}

export async function getGeographicValidation() {
  return geographicValidation;
}

export async function getRiskAssessment() {
  return riskAssessment;
}

export async function getCasualtyAssessment() {
  return casualtyAssessment;
}

/*
 * Backend-ready helper.
 *
 * Later we can replace the mock functions above with calls such as:
 *
 * fetch(`${API_BASE}/api/mission`)
 *
 * without changing the React components.
 */
export async function backendRequest<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
  });

  if (!response.ok) {
    throw new Error(
      `Backend request failed: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}