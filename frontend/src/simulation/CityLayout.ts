export const CITY_BOUNDARY = 200;
export const ROAD_SPACING = 100;
export const ROAD_CENTERS = [0, ROAD_SPACING, CITY_BOUNDARY] as const;
export const ROAD_WIDTH = 48;
export const ROAD_HALF_WIDTH = ROAD_WIDTH / 2;
export const ROAD_EXTENSION = 48;
export const BLOCK_SIZE = ROAD_SPACING - ROAD_WIDTH;
export const BLOCK_SIDEWALK = 3;
export const BLOCK_ORIGINS = ROAD_CENTERS.slice(0, -1).map(
  (center) => center + ROAD_HALF_WIDTH,
);
export const CROSSWALK_OFFSET = ROAD_HALF_WIDTH + 6;
export const SIGNAL_OFFSET = ROAD_HALF_WIDTH + 4;
