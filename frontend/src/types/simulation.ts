export type Direction = "north" | "south" | "east" | "west";

export type VehicleState = {
  id: string;
  x: number;
  y: number;
  direction: Direction;
  heading: number;
  speed: number;
  motionState: "moving" | "stopped" | "queued";
  waitTime: number;
};

export type IntersectionState = {
  row: number;
  column: number;
  x: number;
  y: number;
  northSouth: "red" | "yellow" | "green";
  eastWest: "red" | "yellow" | "green";
};

export type SimulationStatus = {
  running: boolean;
  speed: number;
  elapsed: number;
  scenario: "light" | "moderate" | "heavy";
  seed: number;
  vehicle_count: number;
  stopped_count: number;
  average_wait: number;
  served_count: number;
  total_wait_time: number;
  intersections: number;
  vehicles?: VehicleState[];
  intersectionStates?: IntersectionState[];
};

export type TrainingGeneration = {
  generation: number;
  best_fitness: number;
  mean_fitness: number;
  species: number;
  population_size: number;
  best_genome: number;
};

export type TrainingStatus = {
  running: boolean;
  stop_requested: boolean;
  generation: number;
  target_generations: number;
  best_fitness: number | null;
  mean_fitness: number | null;
  species: number;
  population_size: number;
  best_genome: number | null;
  best_genome_generation: number | null;
  scenario: string | null;
  seed: number | null;
  history: TrainingGeneration[];
  error: string | null;
};

export type BenchmarkResult = {
  strategy: "fixed-time" | "rule-based" | "neat";
  initial_vehicles: number;
  served_count: number;
  remaining_vehicles: number;
  served_percentage: number;
  total_wait_time: number;
  average_wait_per_vehicle: number;
  throughput_per_minute: number;
  fitness: number;
  simulation_seconds: number;
};

export type BenchmarkStatus = {
  scenario: "light" | "moderate" | "heavy";
  seed: number;
  steps: number;
  step_seconds: number;
  results: BenchmarkResult[];
};

export type ExperimentRecord = {
  id: string;
  name: string;
  created_at: string;
  configuration: {
    scenario: "light" | "moderate" | "heavy";
    seed: number;
    steps: number;
    step_seconds: number;
  };
  training: {
    generations: number;
    target_generations: number;
    best_fitness: number;
    mean_fitness: number | null;
    genome_id: number;
    genome_generation: number;
    training_scenario: string;
    training_seed: number;
  };
  results: BenchmarkResult[];
};
