import { CameraState, getCameraScale, projectPoint } from "./camera";
import {
  CROSSWALK_OFFSET,
  ROAD_CENTERS,
  ROAD_EXTENSION,
  ROAD_HALF_WIDTH,
  ROAD_WIDTH,
} from "./CityLayout";

type WorldPoint = readonly [number, number];
type RoadAxis = "x" | "y";

export class RoadRenderer {
  draw(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ) {
    for (const center of ROAD_CENTERS) {
      this.drawRoadBand(context, width, height, camera, center, "x", ROAD_WIDTH + 6, "#737b73");
      this.drawRoadBand(context, width, height, camera, center, "y", ROAD_WIDTH + 6, "#737b73");
    }

    for (const center of ROAD_CENTERS) {
      this.drawRoadBand(context, width, height, camera, center, "x", ROAD_WIDTH, "#283236", "#596469");
      this.drawRoadBand(context, width, height, camera, center, "y", ROAD_WIDTH, "#283236", "#596469");
    }

    this.drawLaneEdges(context, width, height, camera);
    this.drawCenterLines(context, width, height, camera);
    this.drawCrosswalks(context, width, height, camera);
  }

  private drawRoadBand(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    center: number,
    axis: RoadAxis,
    roadWidth: number,
    fill: string,
    stroke?: string,
  ) {
    const halfWidth = roadWidth / 2;
    const start = -ROAD_EXTENSION;
    const end = ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION;
    const coordinates: WorldPoint[] =
      axis === "x"
        ? [
            [center - halfWidth, start],
            [center + halfWidth, start],
            [center + halfWidth, end],
            [center - halfWidth, end],
          ]
        : [
            [start, center - halfWidth],
            [end, center - halfWidth],
            [end, center + halfWidth],
            [start, center + halfWidth],
          ];
    this.drawWorldPolygon(context, coordinates, camera, width, height, fill, stroke);
  }

  private drawLaneEdges(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ) {
    const edgeOffset = ROAD_HALF_WIDTH - 4;
    const start = -ROAD_EXTENSION;
    const end = ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION;
    for (const center of ROAD_CENTERS) {
      for (const offset of [-edgeOffset, edgeOffset]) {
        this.drawWorldLine(
          context,
          [center + offset, start],
          [center + offset, end],
          camera,
          width,
          height,
          "rgba(218, 222, 207, 0.34)",
          0.8,
        );
        this.drawWorldLine(
          context,
          [start, center + offset],
          [end, center + offset],
          camera,
          width,
          height,
          "rgba(218, 222, 207, 0.34)",
          0.8,
        );
      }
    }
  }

  private drawCenterLines(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ) {
    const start = -ROAD_EXTENSION;
    const end = ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION;
    for (const center of ROAD_CENTERS) {
      for (let offset = start; offset < end; offset += 24) {
        if (ROAD_CENTERS.some((intersection) => Math.abs(offset - intersection) < CROSSWALK_OFFSET + 12)) {
          continue;
        }
        const segmentEnd = Math.min(offset + 10, end);
        this.drawWorldLine(
          context,
          [center, offset],
          [center, segmentEnd],
          camera,
          width,
          height,
          "rgba(230, 194, 110, 0.78)",
          1.2,
        );
        this.drawWorldLine(
          context,
          [offset, center],
          [segmentEnd, center],
          camera,
          width,
          height,
          "rgba(230, 194, 110, 0.78)",
          1.2,
        );
      }
    }
  }

  private drawCrosswalks(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ) {
    const stripeOffsets = [-8, 0, 8];
    const halfRoadWidth = ROAD_HALF_WIDTH - 4;
    for (const x of ROAD_CENTERS) {
      for (const y of ROAD_CENTERS) {
        for (const side of [-1, 1]) {
          for (const stripe of stripeOffsets) {
            const acrossHorizontalRoad: WorldPoint[] = [
              [x - halfRoadWidth, y + side * CROSSWALK_OFFSET + stripe],
              [x + halfRoadWidth, y + side * CROSSWALK_OFFSET + stripe],
              [x + halfRoadWidth, y + side * CROSSWALK_OFFSET + stripe + 3],
              [x - halfRoadWidth, y + side * CROSSWALK_OFFSET + stripe + 3],
            ];
            const acrossVerticalRoad: WorldPoint[] = [
              [x + side * CROSSWALK_OFFSET + stripe, y - halfRoadWidth],
              [x + side * CROSSWALK_OFFSET + stripe + 3, y - halfRoadWidth],
              [x + side * CROSSWALK_OFFSET + stripe + 3, y + halfRoadWidth],
              [x + side * CROSSWALK_OFFSET + stripe, y + halfRoadWidth],
            ];
            this.drawWorldPolygon(
              context,
              acrossHorizontalRoad,
              camera,
              width,
              height,
              "rgba(232, 224, 191, 0.76)",
            );
            this.drawWorldPolygon(
              context,
              acrossVerticalRoad,
              camera,
              width,
              height,
              "rgba(232, 224, 191, 0.76)",
            );
          }
        }
      }
    }
  }

  private drawWorldPolygon(
    context: CanvasRenderingContext2D,
    coordinates: readonly WorldPoint[],
    camera: CameraState,
    width: number,
    height: number,
    fill: string,
    stroke?: string,
  ) {
    const points = coordinates.map(([x, y]) => projectPoint(x, y, camera, width, height));
    context.beginPath();
    context.moveTo(points[0].x, points[0].y);
    points.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = fill;
    context.fill();
    if (stroke) {
      context.strokeStyle = stroke;
      context.lineWidth = 1;
      context.stroke();
    }
  }

  private drawWorldLine(
    context: CanvasRenderingContext2D,
    from: WorldPoint,
    to: WorldPoint,
    camera: CameraState,
    width: number,
    height: number,
    color: string,
    worldWidth: number,
  ) {
    const start = projectPoint(from[0], from[1], camera, width, height);
    const end = projectPoint(to[0], to[1], camera, width, height);
    context.strokeStyle = color;
    context.lineWidth = Math.max(1, worldWidth * getCameraScale(camera, width, height));
    context.beginPath();
    context.moveTo(start.x, start.y);
    context.lineTo(end.x, end.y);
    context.stroke();
  }
}
