import { CameraState, getCameraScale, projectPoint } from "./camera";
import type { IntersectionState } from "../types/simulation";
import { SIGNAL_OFFSET } from "./CityLayout";
import type { SceneRenderItem } from "./SceneRenderItem";

export class TrafficLightRenderer {
  getRenderItems(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    intersections: IntersectionState[] | undefined,
  ): SceneRenderItem[] {
    const scale = getCameraScale(camera, width, height);
    return (intersections ?? []).flatMap((intersection) =>
      [
        {
          x: intersection.x - SIGNAL_OFFSET,
          y: intersection.y + SIGNAL_OFFSET,
          state: intersection.northSouth,
        },
        {
          x: intersection.x + SIGNAL_OFFSET,
          y: intersection.y - SIGNAL_OFFSET,
          state: intersection.eastWest,
        },
      ].map(({ x, y, state }) => ({
        depth: x + y,
        draw: () => this.drawPole(context, width, height, camera, x, y, scale, state),
      })),
    );
  }

  private drawPole(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    worldX: number,
    worldY: number,
    scale: number,
    state: "red" | "yellow" | "green",
  ) {
    const base = projectPoint(worldX, worldY, camera, width, height);
    const housingWidth = 6 * scale;
    const housingHeight = 15 * scale;
    const housingY = base.y - 22 * scale;

    context.fillStyle = "rgba(5, 10, 11, 0.38)";
    context.beginPath();
    context.ellipse(base.x, base.y + scale, 3 * scale, 1.5 * scale, 0, 0, Math.PI * 2);
    context.fill();

    context.strokeStyle = "#68777a";
    context.lineWidth = Math.max(1, scale);
    context.beginPath();
    context.moveTo(base.x, base.y);
    context.lineTo(base.x, housingY + housingHeight);
    context.stroke();

    context.fillStyle = "#10181a";
    context.beginPath();
    context.roundRect(
      base.x - housingWidth / 2,
      housingY,
      housingWidth,
      housingHeight,
      1.5 * scale,
    );
    context.fill();

    const colors = ["red", "yellow", "green"] as const;
    const lights = { red: "#ed6a67", yellow: "#e4bd62", green: "#70c58a" };
    colors.forEach((color, index) => {
      context.fillStyle = color === state ? lights[color] : "#435052";
      context.beginPath();
      context.arc(
        base.x,
        housingY + (3 + index * 4.5) * scale,
        1.15 * scale,
        0,
        Math.PI * 2,
      );
      context.fill();
    });
  }
}
