export type Direction = "north" | "south" | "east" | "west";

export type VehicleState = {
  id: string;
  x: number;
  y: number;
  direction: Direction;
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
  vehicleCount: number;
  stoppedCount: number;
  averageWait: number;
  intersections: number;
  vehicles?: VehicleState[];
  intersectionStates?: IntersectionState[];
};
