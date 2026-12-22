import { CameraState, projectPoint } from "./camera";
import type { IntersectionState } from "../types/simulation";

export class AnalyticsOverlay {
  draw(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    intersections: IntersectionState[] | undefined,
  ) {
    intersections?.forEach((intersection) => {
      const point = projectPoint(intersection.x, intersection.y, camera, width, height);
      context.strokeStyle =
        intersection.northSouth === "green" || intersection.eastWest === "green"
          ? "rgba(112, 197, 138, 0.42)"
          : "rgba(237, 106, 103, 0.42)";
      context.lineWidth = 2;
      context.beginPath();
      context.arc(point.x, point.y, 24 * camera.zoom, 0, Math.PI * 2);
      context.stroke();
    });
  }
}
