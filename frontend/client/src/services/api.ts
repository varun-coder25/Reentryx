// REENTRY-X Orbital Instrument style: this service boundary keeps mock telemetry replaceable by REST calls without scattering data across views.

export type Mission = {
  name: string;
  date: string;
  norad: string;
  cospar: string;
};

export type Fragment = {
  id: string;
  name: string;
  shortName: string;
  material: string;
  status: "GROUND IMPACT" | "NO GROUND IMPACT";
  risk: number | null;
  coordinates: [number, number] | null;
  downrange: string | null;
  velocity: string | null;
  flightTime: string | null;
  consequenceRadius: string | null;
  populationExposure: string | null;
  casualtyIndex: string | null;
  classification: string | null;
};

export type TrajectoryPoint = {
  altitude: number;
  velocity: number;
  angle: number;
  density: number;
  drag: number;
};

export type TrajectoryValidation = {
  meanGeographicError: number;
  median: number;
  best: number;
  worst: number;
  meanVelocityError: number;
  maxVelocityError: number;
};

export type GeographicValidation = {
  references: string;
  datasets: string[];
};

export type RiskAssessment = {
  classification: string;
  maximum: number;
  average: number;
};

export type CasualtyAssessment = {
  maximumIndex: string;
  classification: string;
};

export type ImpactLocation = Fragment & { coordinates: [number, number] };

const mission: Mission = {
  name: "Falcon 9 R/B 62878",
  date: "February 19, 2025 Re-entry",
  norad: "62878",
  cospar: "2025-022Y",
};

const fragments: Fragment[] = [
  {
    id: "lox",
    name: "LOX Tank",
    shortName: "LOX",
    material: "Aluminium alloy pressure vessel",
    status: "GROUND IMPACT",
    risk: 0.235,
    coordinates: [53.16306, 6.18655],
    downrange: "2,814 km",
    velocity: "0.71 km/s",
    flightTime: "06:42",
    consequenceRadius: "15.00 km",
    populationExposure: "353,429",
    casualtyIndex: "23.53/100",
    classification: "MODERATE",
  },
  {
    id: "rp1",
    name: "RP-1 Fuel Tank",
    shortName: "RP-1",
    material: "Kerosene tank structure",
    status: "GROUND IMPACT",
    risk: 0.234,
    coordinates: [53.16392, 6.13281],
    downrange: "2,809 km",
    velocity: "0.68 km/s",
    flightTime: "06:39",
    consequenceRadius: "14.58 km",
    populationExposure: "333,794",
    casualtyIndex: "23.36/100",
    classification: "MODERATE",
  },
  {
    id: "merlin",
    name: "Merlin Vacuum Engine",
    shortName: "MERLIN",
    material: "Niobium nozzle / turbomachinery",
    status: "GROUND IMPACT",
    risk: 0.218,
    coordinates: [53.16096, 6.31307],
    downrange: "2,826 km",
    velocity: "0.92 km/s",
    flightTime: "06:51",
    consequenceRadius: "11.73 km",
    populationExposure: "215,984",
    casualtyIndex: "21.77/100",
    classification: "MODERATE",
  },
  {
    id: "copv",
    name: "COPV / Pressure Vessels",
    shortName: "COPV",
    material: "Composite overwrapped pressure vessel",
    status: "GROUND IMPACT",
    risk: 0.152,
    coordinates: [53.16328, 6.17304],
    downrange: "2,812 km",
    velocity: "0.44 km/s",
    flightTime: "06:40",
    consequenceRadius: "4.47 km",
    populationExposure: "31,416",
    casualtyIndex: "15.16/100",
    classification: "MODERATE",
  },
  {
    id: "structure",
    name: "Primary Tank Structure / Remaining Hardware",
    shortName: "STRUCTURE",
    material: "Unresolved / non-impacting",
    status: "NO GROUND IMPACT",
    risk: null,
    coordinates: null,
    downrange: null,
    velocity: null,
    flightTime: null,
    consequenceRadius: null,
    populationExposure: null,
    casualtyIndex: null,
    classification: null,
  },
];

const trajectory: TrajectoryPoint[] = [
  { altitude: 85, velocity: 7.481, angle: -2.8, density: 0.00001, drag: 0.04 },
  { altitude: 80, velocity: 7.41, angle: -2.96, density: 0.00002, drag: 0.07 },
  { altitude: 70, velocity: 7.18, angle: -3.18, density: 0.00011, drag: 0.15 },
  { altitude: 60, velocity: 6.84, angle: -3.42, density: 0.00032, drag: 0.28 },
  { altitude: 50, velocity: 6.42, angle: -3.73, density: 0.00103, drag: 0.46 },
  { altitude: 40, velocity: 5.77, angle: -4.18, density: 0.00399, drag: 0.72 },
  { altitude: 30, velocity: 4.91, angle: -4.94, density: 0.0184, drag: 0.96 },
  { altitude: 20, velocity: 3.72, angle: -6.12, density: 0.0889, drag: 1.11 },
];

const trajectoryValidation: TrajectoryValidation = {
  meanGeographicError: 456.62,
  median: 505.73,
  best: 0,
  worst: 757.95,
  meanVelocityError: 0.583,
  maxVelocityError: 2.267,
};

const geographicValidation: GeographicValidation = {
  references: "Reconstructed ballistic-fit validation references",
  datasets: [
    "ballistic_fit_sharedstart_1.h5",
    "ballistic_fit_sharedstart_2.h5",
    "ballistic_fit_sharedstart_5_1.h5",
    "ballistic_fit_sharedstart_9_1.h5",
  ],
};

const riskAssessment: RiskAssessment = {
  classification: "LOW",
  maximum: 0.235,
  average: 0.210,
};

const casualtyAssessment: CasualtyAssessment = {
  maximumIndex: "23.53/100",
  classification: "MODERATE",
};

const delay = <T,>(value: T): Promise<T> => Promise.resolve(value);

export const getMission = (): Promise<Mission> => delay(mission);
export const getTrajectory = (): Promise<TrajectoryPoint[]> => delay(trajectory);
export const getTrajectoryValidation = (): Promise<TrajectoryValidation> => delay(trajectoryValidation);
export const getGeographicValidation = (): Promise<GeographicValidation> => delay(geographicValidation);
export const getFragments = (): Promise<Fragment[]> => delay(fragments);
export const getImpactLocations = (): Promise<ImpactLocation[]> => delay(
  fragments.filter((fragment): fragment is ImpactLocation => fragment.coordinates !== null),
);
export const getRiskAssessment = (): Promise<RiskAssessment> => delay(riskAssessment);
export const getCasualtyAssessment = (): Promise<CasualtyAssessment> => delay(casualtyAssessment);
