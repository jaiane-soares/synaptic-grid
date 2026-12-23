import { CameraState, getCameraScale, projectPoint } from "./camera";
import type { VehicleState } from "../types/simulation";
import type { SceneRenderItem } from "./SceneRenderItem";

const INTERPOLATION_INTERVAL_MS = 250;

type VehicleSample = {
  fromX: number;
  fromY: number;
  fromHeading: number;
  x: number;
  y: number;
  heading: number;
  receivedAt: number;
};

export class VehicleRenderer {
  private samples = new Map<string, VehicleSample>();

  getRenderItems(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    vehicles: VehicleState[] | undefined,
  ): SceneRenderItem[] {
    const now = performance.now();
    const presentIds = new Set<string>();
    const items = (vehicles ?? []).map((vehicle) => {
      presentIds.add(vehicle.id);
      const sample = this.sampleVehicle(vehicle, now);
      const progress = Math.min((now - sample.receivedAt) / INTERPOLATION_INTERVAL_MS, 1);
      const displayVehicle = {
        ...vehicle,
        x: this.lerp(sample.fromX, sample.x, progress),
        y: this.lerp(sample.fromY, sample.y, progress),
        heading: this.lerpAngle(sample.fromHeading, sample.heading, progress),
      };
      return {
        depth: displayVehicle.x + displayVehicle.y,
        draw: () => this.drawVehicle(context, width, height, camera, displayVehicle),
      };
    });
    for (const id of this.samples.keys()) {
      if (!presentIds.has(id)) this.samples.delete(id);
    }
    return items;
  }

  private drawVehicle(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    vehicle: VehicleState,
  ) {
    const scale = getCameraScale(camera, width, height);
    const vehicleIndex = Number(vehicle.id.split("-").at(-1)) || 0;
    const vehicleType = vehicleIndex % 12;
    const bodyLength = vehicleType < 2 ? 18 : vehicleType < 4 ? 12 : 8;
    const bodyWidth = vehicleType < 2 ? 7 : 5;
    const headingX = Math.cos(vehicle.heading);
    const headingY = Math.sin(vehicle.heading);
    const pointAt = (along: number, across: number) =>
      projectPoint(
        vehicle.x + headingX * along - headingY * across,
        vehicle.y + headingY * along + headingX * across,
        camera,
        width,
        height,
      );
    const body = [
      pointAt(-bodyLength / 2, -bodyWidth / 2),
      pointAt(bodyLength / 2, -bodyWidth / 2),
      pointAt(bodyLength / 2, bodyWidth / 2),
      pointAt(-bodyLength / 2, bodyWidth / 2),
    ];
    const drawPolygon = (points: { x: number; y: number }[]) => {
      context.beginPath();
      context.moveTo(points[0].x, points[0].y);
      points.slice(1).forEach((point) => context.lineTo(point.x, point.y));
      context.closePath();
    };
    const drawLight = (along: number, across: number, color: string) => {
      const light = pointAt(along, across);
      context.fillStyle = color;
      context.beginPath();
      context.arc(light.x, light.y, Math.max(0.7, scale * 0.6), 0, Math.PI * 2);
      context.fill();
    };

    context.save();
    context.fillStyle = "rgba(4, 9, 10, 0.44)";
    drawPolygon(body.map((corner) => ({ x: corner.x + 2 * scale, y: corner.y + 3 * scale })));
    context.fill();

    context.fillStyle = "#182427";
    for (const along of [-bodyLength * 0.28, bodyLength * 0.28]) {
      for (const side of [-1, 1]) {
        const across = side * bodyWidth * 0.48;
        const wheel = [
          pointAt(along - bodyLength * 0.07, across - side * bodyWidth * 0.09),
          pointAt(along + bodyLength * 0.07, across - side * bodyWidth * 0.09),
          pointAt(along + bodyLength * 0.07, across + side * bodyWidth * 0.09),
          pointAt(along - bodyLength * 0.07, across + side * bodyWidth * 0.09),
        ];
        drawPolygon(wheel);
        context.fill();
      }
    }

    context.fillStyle =
      vehicle.motionState === "queued"
        ? "#dd8062"
        : vehicle.motionState === "stopped"
          ? "#e5a84b"
          : "#72c6cf";
    context.strokeStyle = "rgba(18, 30, 33, 0.9)";
    context.lineWidth = Math.max(0.7, scale * 0.55);
    drawPolygon(body);
    context.fill();
    context.stroke();

    const cabin = [
        pointAt(-bodyLength * 0.12, -bodyWidth * 0.34),
        pointAt(bodyLength * 0.24, -bodyWidth * 0.34),
        pointAt(bodyLength * 0.24, bodyWidth * 0.34),
        pointAt(-bodyLength * 0.12, bodyWidth * 0.34),
    ];
    context.fillStyle = "#24373b";
    drawPolygon(cabin);
    context.fill();

    drawLight(
      bodyLength * 0.43,
      -bodyWidth * 0.27,
      vehicle.motionState === "moving" ? "#f0e2b0" : "#c2b98f",
    );
    drawLight(
      bodyLength * 0.43,
      bodyWidth * 0.27,
      vehicle.motionState === "moving" ? "#f0e2b0" : "#c2b98f",
    );
    const tailLight =
      vehicle.motionState === "moving" ? "#a6544c" : "#ef7667";
    drawLight(-bodyLength * 0.43, -bodyWidth * 0.27, tailLight);
    drawLight(-bodyLength * 0.43, bodyWidth * 0.27, tailLight);
    context.restore();
  }

  private sampleVehicle(vehicle: VehicleState, now: number): VehicleSample {
    const previous = this.samples.get(vehicle.id);
    if (
      previous &&
      previous.x === vehicle.x &&
      previous.y === vehicle.y &&
      previous.heading === vehicle.heading
    ) {
      return previous;
    }

    const from = previous ? this.interpolateSample(previous, now) : vehicle;
    const sample: VehicleSample = {
      fromX: from.x,
      fromY: from.y,
      fromHeading: from.heading,
      x: vehicle.x,
      y: vehicle.y,
      heading: vehicle.heading,
      receivedAt: now,
    };
    this.samples.set(vehicle.id, sample);
    return sample;
  }

  private interpolateSample(sample: VehicleSample, now: number) {
    const progress = Math.min((now - sample.receivedAt) / INTERPOLATION_INTERVAL_MS, 1);
    return {
      x: this.lerp(sample.fromX, sample.x, progress),
      y: this.lerp(sample.fromY, sample.y, progress),
      heading: this.lerpAngle(sample.fromHeading, sample.heading, progress),
    };
  }

  private lerp(start: number, end: number, progress: number) {
    return start + (end - start) * progress;
  }

  private lerpAngle(start: number, end: number, progress: number) {
    const difference = Math.atan2(Math.sin(end - start), Math.cos(end - start));
    return start + difference * progress;
  }
}
