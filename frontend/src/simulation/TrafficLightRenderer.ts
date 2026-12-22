import { CameraState, projectPoint } from "./camera";
import type { IntersectionState } from "../types/simulation";

export class TrafficLightRenderer {
  draw(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    intersections: IntersectionState[] | undefined,
  ) {
    intersections?.forEach((intersection) => {
      const point = projectPoint(intersection.x, intersection.y, camera, width, height);
      this.drawPole(context, point.x - 10 * camera.zoom, point.y, camera, intersection.northSouth);
      this.drawPole(context, point.x + 10 * camera.zoom, point.y, camera, intersection.eastWest);
    });
  }

  private drawPole(
    context: CanvasRenderingContext2D,
    x: number,
    y: number,
    camera: CameraState,
    state: "red" | "yellow" | "green",
  ) {
    const radius = 3.5 * camera.zoom;
    context.fillStyle = "#10181a";
    context.beginPath();
    context.roundRect(x - radius, y - 18 * camera.zoom, radius * 2, 22 * camera.zoom, radius);
    context.fill();

    const colors = {
      red: "#ed6a67",
      yellow: "#e4bd62",
      green: "#70c58a",
    };
    context.fillStyle = colors[state];
    context.beginPath();
    context.arc(x, y - 12 * camera.zoom, radius * 0.72, 0, Math.PI * 2);
    context.fill();
  }
}
