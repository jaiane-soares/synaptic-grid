import { CameraState, projectPoint } from "./camera";

export class EnvironmentRenderer {
  private trees = [
    [30, 98], [74, 18], [126, 82], [176, 32],
    [18, 168], [82, 176], [176, 178], [132, 128],
  ];

  draw(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    this.trees.forEach(([x, y], index) => {
      const base = projectPoint(x, y, camera, width, height);
      const trunkHeight = 10 * camera.zoom;
      context.fillStyle = "#4b604a";
      context.fillRect(base.x - 1.5, base.y - trunkHeight, 3, trunkHeight);
      context.beginPath();
      context.arc(base.x, base.y - trunkHeight - 4 * camera.zoom, (7 + index % 3) * camera.zoom, 0, Math.PI * 2);
      context.fillStyle = index % 2 === 0 ? "#5f8d67" : "#6e9b70";
      context.fill();
    });
  }
}
