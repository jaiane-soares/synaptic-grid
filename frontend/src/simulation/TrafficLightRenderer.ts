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
    return (intersections ?? []).map((intersection) => {
      const x = intersection.x + SIGNAL_OFFSET;
      const y = intersection.y + SIGNAL_OFFSET;
      return {
        depth: x + y,
        draw: () =>
          this.drawPole(
            context,
            width,
            height,
            camera,
            x,
            y,
            scale,
            intersection.northSouth,
            intersection.eastWest,
          ),
      };
    });
  }

  private drawPole(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    worldX: number,
    worldY: number,
    scale: number,
    northSouth: "red" | "yellow" | "green",
    eastWest: "red" | "yellow" | "green",
  ) {
    const base = projectPoint(worldX, worldY, camera, width, height);
    const housingWidth = 19 * scale;
    const housingHeight = 14 * scale;
    const housingY = base.y - 21 * scale;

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

    const lights = { red: "#ed6a67", yellow: "#e4bd62", green: "#70c58a" };
    const axes = [
      { label: "N/S", state: northSouth },
      { label: "E/W", state: eastWest },
    ];
    context.font = `${Math.max(4.5, 5.5 * scale)}px sans-serif`;
    context.textAlign = "left";
    context.textBaseline = "middle";
    axes.forEach(({ label, state }, index) => {
      const lightY = housingY + (4 + index * 6) * scale;
      context.fillStyle = lights[state];
      context.beginPath();
      context.arc(
        base.x - 6 * scale,
        lightY,
        1.6 * scale,
        0,
        Math.PI * 2,
      );
      context.fill();
      context.fillStyle = "#b9c3bd";
      context.fillText(label, base.x - 3.5 * scale, lightY);
    });
  }
}
