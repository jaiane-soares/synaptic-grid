import { CITY_BOUNDARY, ROAD_EXTENSION } from "./CityLayout";

export type CameraState = {
  zoom: number;
  offsetX: number;
  offsetY: number;
};

const MAX_BUILDING_HEIGHT = 100;
const ISO_X = Math.sqrt(3) / 2;
const ISO_Y = 0.5;
const CITY_MIN = -ROAD_EXTENSION;
const CITY_MAX = CITY_BOUNDARY + ROAD_EXTENSION;
const CITY_SPAN = CITY_MAX - CITY_MIN;
const WORLD_WIDTH = CITY_SPAN * 2 * ISO_X;
const WORLD_HEIGHT = CITY_SPAN * 2 * ISO_Y + MAX_BUILDING_HEIGHT;
const WORLD_MIN_Y =
  (2 * CITY_MIN - 2 * CITY_BOUNDARY) * ISO_Y - MAX_BUILDING_HEIGHT;
const WORLD_MAX_Y = (2 * CITY_MAX - 2 * CITY_BOUNDARY) * ISO_Y;
const WORLD_CENTER_Y = (WORLD_MIN_Y + WORLD_MAX_Y) / 2;

export function getCameraScale(
  camera: CameraState,
  canvasWidth: number,
  canvasHeight: number,
) {
  return (
    Math.min(
      (canvasWidth - 64) / WORLD_WIDTH,
      (canvasHeight - 64) / WORLD_HEIGHT,
    ) * camera.zoom
  );
}

export function projectPoint(
  x: number,
  y: number,
  camera: CameraState,
  canvasWidth: number,
  canvasHeight: number,
) {
  const scale = getCameraScale(camera, canvasWidth, canvasHeight);
  return {
    x: canvasWidth / 2 + camera.offsetX + (x - y) * ISO_X * scale,
    y:
      canvasHeight / 2 +
      camera.offsetY +
      ((x + y - 2 * CITY_BOUNDARY) * ISO_Y - WORLD_CENTER_Y) * scale,
  };
}

export function projectHeading(heading: number) {
  const worldX = Math.cos(heading);
  const worldY = Math.sin(heading);
  return Math.atan2(
    (worldX + worldY) * ISO_Y,
    (worldX - worldY) * ISO_X,
  );
}
