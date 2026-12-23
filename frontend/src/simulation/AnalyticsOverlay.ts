import { CameraState, getCameraScale, projectPoint } from "./camera";
import type { IntersectionState } from "../types/simulation";

export class AnalyticsOverlay {
  draw(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    intersections: IntersectionState[] | undefined,
  ) {
    const scale = getCameraScale(camera, width, height);
    intersections?.forEach((intersection) => {
      const point = projectPoint(intersection.x, intersection.y, camera, width, height);
      context.strokeStyle =
        intersection.northSouth === "green" || intersection.eastWest === "green"
          ? "rgba(112, 197, 138, 0.42)"
          : "rgba(237, 106, 103, 0.42)";
      context.lineWidth = 1.5 * scale;
      context.beginPath();
      context.arc(point.x, point.y, 27 * scale, 0, Math.PI * 2);
      context.stroke();
    });
  }
}
