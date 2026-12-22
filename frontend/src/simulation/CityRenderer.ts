import { CameraState, projectPoint } from "./camera";
import type { IntersectionState, SimulationStatus, VehicleState } from "../types/simulation";
import { BuildingRenderer } from "./BuildingRenderer";
import { EnvironmentRenderer } from "./EnvironmentRenderer";
import { TrafficLightRenderer } from "./TrafficLightRenderer";
import { AnalyticsOverlay } from "./AnalyticsOverlay";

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

  draw(context: CanvasRenderingContext2D, width: number, height: number, options: RendererOptions) {
    context.clearRect(0, 0, width, height);
    this.drawGround(context, width, height, options.camera);
    this.drawRoadNetwork(context, width, height, options.camera);
    this.drawBlocks(context, width, height, options.camera);
    this.drawIntersections(context, width, height, options.camera);
    this.buildingRenderer.draw(context, width, height, options.camera);
    this.environmentRenderer.draw(context, width, height, options.camera);
    this.trafficLightRenderer.draw(
      context,
      width,
      height,
      options.camera,
      options.status?.intersectionStates,
    );
    if (options.analytics) {
      this.analyticsOverlay.draw(
        context,
        width,
        height,
        options.camera,
        options.status?.intersectionStates,
      );
    }
    this.drawVehicles(context, width, height, options.camera, options.status);
  }

  private drawGround(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    context.fillStyle = "#091319";
    context.fillRect(0, 0, width, height);

    context.save();
    context.strokeStyle = "rgba(116, 157, 164, 0.09)";
    context.lineWidth = 1;
    for (let i = -400; i <= 400; i += 20) {
      const a = projectPoint(i, -220, camera, width, height);
      const b = projectPoint(i, 420, camera, width, height);
      context.beginPath();
      context.moveTo(a.x, a.y);
      context.lineTo(b.x, b.y);
      context.stroke();

      const c = projectPoint(-220, i, camera, width, height);
      const d = projectPoint(420, i, camera, width, height);
      context.beginPath();
      context.moveTo(c.x, c.y);
      context.lineTo(d.x, d.y);
      context.stroke();
    }
    context.restore();
  }

  private drawRoadNetwork(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    for (let coordinate = 0; coordinate <= 200; coordinate += 100) {
      this.drawRoadBand(context, coordinate - 24, coordinate + 24, "vertical", width, height, camera);
      this.drawRoadBand(context, coordinate - 24, coordinate + 24, "horizontal", width, height, camera);
    }
  }

  private drawRoadBand(
    context: CanvasRenderingContext2D,
    start: number,
    end: number,
    direction: "vertical" | "horizontal",
    width: number,
    height: number,
    camera: CameraState,
  ) {
    const points =
      direction === "vertical"
        ? [
            projectPoint(start, -30, camera, width, height),
            projectPoint(end, -30, camera, width, height),
            projectPoint(end, 230, camera, width, height),
            projectPoint(start, 230, camera, width, height),
          ]
        : [
            projectPoint(-30, start, camera, width, height),
            projectPoint(230, start, camera, width, height),
            projectPoint(230, end, camera, width, height),
            projectPoint(-30, end, camera, width, height),
          ];

    context.beginPath();
    context.moveTo(points[0].x, points[0].y);
    points.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = "#26343a";
    context.fill();
    context.strokeStyle = "#4a5c62";
    context.stroke();

    const center = direction === "vertical" ? (start + end) / 2 : (start + end) / 2;
    for (let offset = -20; offset <= 220; offset += 30) {
      const point =
        direction === "vertical"
          ? projectPoint(center, offset, camera, width, height)
          : projectPoint(offset, center, camera, width, height);
      context.fillStyle = "rgba(220, 235, 225, 0.32)";
      context.fillRect(point.x - 1.5, point.y - 1.5, 3, 3);
    }
  }

  private drawBlocks(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    for (let row = 0; row < 2; row += 1) {
      for (let column = 0; column < 2; column += 1) {
        const x = 38 + column * 124;
        const y = 38 + row * 124;
        this.drawBlock(context, x, y, width, height, camera, row * 2 + column);
      }
    }
  }

  private drawBlock(
    context: CanvasRenderingContext2D,
    x: number,
    y: number,
    width: number,
    height: number,
    camera: CameraState,
    index: number,
  ) {
    const corners = [
      projectPoint(x, y, camera, width, height),
      projectPoint(x + 48, y, camera, width, height),
      projectPoint(x + 48, y + 48, camera, width, height),
      projectPoint(x, y + 48, camera, width, height),
    ];

    context.beginPath();
    context.moveTo(corners[0].x, corners[0].y);
    corners.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = ["#1b302f", "#223431", "#1d3438", "#243536"][index % 4];
    context.fill();
  }

  private drawIntersections(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    for (let row = 0; row < 3; row += 1) {
      for (let column = 0; column < 3; column += 1) {
        const point = projectPoint(column * 100, row * 100, camera, width, height);
        context.fillStyle = "#1d292d";
        context.beginPath();
        context.arc(point.x, point.y, 15 * camera.zoom, 0, Math.PI * 2);
        context.fill();
      }
    }
  }

  private drawVehicles(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    status: SimulationStatus | null,
  ) {
    status?.vehicles?.forEach((vehicle) => this.drawVehicle(context, width, height, camera, vehicle));
  }

  private drawVehicle(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    vehicle: VehicleState,
  ) {
    const point = projectPoint(vehicle.x, vehicle.y, camera, width, height);
    context.save();
    context.translate(point.x, point.y);
    context.rotate(vehicle.direction === "east" || vehicle.direction === "west" ? -0.42 : 0.42);
    context.fillStyle = vehicle.waitTime > 0 ? "#e5a84b" : "#72c6cf";
    context.fillRect(-7 * camera.zoom, -3.5 * camera.zoom, 14 * camera.zoom, 7 * camera.zoom);
    context.restore();
  }
}
