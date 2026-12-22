export type CameraState = {
  zoom: number;
  offsetX: number;
  offsetY: number;
};

export function projectPoint(
  x: number,
  y: number,
  camera: CameraState,
  canvasWidth: number,
  canvasHeight: number,
) {
  const scale = 1.75 * camera.zoom;
  return {
    x:
      canvasWidth / 2 +
      camera.offsetX +
      (x - y) * scale,
    y:
      canvasHeight / 2 -
      48 * camera.zoom +
      camera.offsetY +
      (x + y) * 0.88 * scale,
  };
}
