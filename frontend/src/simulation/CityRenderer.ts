import { CameraState, projectPoint } from "./camera";
import type { SimulationStatus } from "../types/simulation";
import { BuildingRenderer } from "./BuildingRenderer";
import { EnvironmentRenderer } from "./EnvironmentRenderer";
import { TrafficLightRenderer } from "./TrafficLightRenderer";
import { AnalyticsOverlay } from "./AnalyticsOverlay";
import { VehicleRenderer } from "./VehicleRenderer";
import {
  BLOCK_ORIGINS,
  BLOCK_SIDEWALK,
  BLOCK_SIZE,
  ROAD_EXTENSION,
  ROAD_CENTERS,
  ROAD_HALF_WIDTH,
} from "./CityLayout";
import { RoadRenderer } from "./RoadRenderer";

type RendererOptions = {
  camera: CameraState;
  analytics: boolean;
  status: SimulationStatus | null;
};

export class CityRenderer {
  private buildingRenderer = new BuildingRenderer();
  private environmentRenderer = new EnvironmentRenderer();
  private trafficLightRenderer = new TrafficLightRenderer();
  private analyticsOverlay = new AnalyticsOverlay();
  private roadRenderer = new RoadRenderer();
  private vehicleRenderer = new VehicleRenderer();

  draw(context: CanvasRenderingContext2D, width: number, height: number, options: RendererOptions) {
    context.clearRect(0, 0, width, height);
    this.drawGround(context, width, height, options.camera);
    this.drawBlocks(context, width, height, options.camera);
    this.roadRenderer.draw(context, width, height, options.camera);
    if (options.analytics) {
      this.analyticsOverlay.draw(
        context,
        width,
        height,
        options.camera,
        options.status?.intersectionStates,
      );
    }
    const renderItems = [
      ...this.environmentRenderer.getRenderItems(context, width, height, options.camera),
      ...this.buildingRenderer.getRenderItems(context, width, height, options.camera),
      ...this.trafficLightRenderer.getRenderItems(
        context,
        width,
        height,
        options.camera,
        options.status?.intersectionStates,
      ),
      ...this.vehicleRenderer.getRenderItems(
        context,
        width,
        height,
        options.camera,
        options.status?.vehicles,
      ),
    ];
    renderItems.sort((a, b) => a.depth - b.depth).forEach(({ draw }) => draw());
  }

  private drawGround(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    const gradient = context.createRadialGradient(
      width * 0.52,
      height * 0.46,
      20,
      width * 0.52,
      height * 0.46,
      Math.max(width, height) * 0.72,
    );
    gradient.addColorStop(0, "#172629");
    gradient.addColorStop(1, "#081116");
    context.fillStyle = gradient;
    context.fillRect(0, 0, width, height);

    this.drawProjectedPolygon(
      context,
      [
        [-ROAD_EXTENSION - 4, -ROAD_EXTENSION - 4],
        [ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION + 4, -ROAD_EXTENSION - 4],
        [
          ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION + 4,
          ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION + 4,
        ],
        [-ROAD_EXTENSION - 4, ROAD_CENTERS[ROAD_CENTERS.length - 1] + ROAD_EXTENSION + 4],
      ],
      camera,
      width,
      height,
      "rgba(82, 112, 103, 0.2)",
      "rgba(170, 192, 168, 0.2)",
    );
  }

  private drawBlocks(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    for (let row = 0; row < ROAD_CENTERS.length - 1; row += 1) {
      for (let column = 0; column < ROAD_CENTERS.length - 1; column += 1) {
        const x = BLOCK_ORIGINS[column];
        const y = BLOCK_ORIGINS[row];
        const lot = [
          [x, y],
          [x + BLOCK_SIZE, y],
          [x + BLOCK_SIZE, y + BLOCK_SIZE],
          [x, y + BLOCK_SIZE],
        ];
        this.drawProjectedPolygon(
          context,
          lot,
          camera,
          width,
          height,
          "#69716a",
          "#899185",
        );
        this.drawProjectedPolygon(
          context,
          [
            [x + BLOCK_SIDEWALK, y + BLOCK_SIDEWALK],
            [x + BLOCK_SIZE - BLOCK_SIDEWALK, y + BLOCK_SIDEWALK],
            [x + BLOCK_SIZE - BLOCK_SIDEWALK, y + BLOCK_SIZE - BLOCK_SIDEWALK],
            [x + BLOCK_SIDEWALK, y + BLOCK_SIZE - BLOCK_SIDEWALK],
          ],
          camera,
          width,
          height,
          ["#30463c", "#35483e", "#30443a", "#3a4b3e"][row * 2 + column],
          "rgba(195, 199, 164, 0.24)",
        );
      }
    }
  }

  private drawProjectedPolygon(
    context: CanvasRenderingContext2D,
    coordinates: number[][],
    camera: CameraState,
    width: number,
    height: number,
    fill: string,
    stroke?: string,
  ) {
    this.drawPolygon(
      context,
      coordinates.map(([x, y]) => projectPoint(x, y, camera, width, height)),
      fill,
      stroke,
    );
  }

  private drawPolygon(
    context: CanvasRenderingContext2D,
    points: { x: number; y: number }[],
    fill: string,
    stroke?: string,
  ) {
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

}
