import { CameraState, getCameraScale, projectHeading, projectPoint } from "./camera";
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
    const point = projectPoint(vehicle.x, vehicle.y, camera, width, height);
    const scale = getCameraScale(camera, width, height);
    const vehicleIndex = Number(vehicle.id.split("-").at(-1)) || 0;
    const vehicleType = vehicleIndex % 12;
    const bodyLength = vehicleType < 2 ? 18 : vehicleType < 4 ? 12 : 8;
    const bodyWidth = vehicleType < 2 ? 7 : 5;

    context.save();
    context.translate(point.x, point.y);
    context.rotate(projectHeading(vehicle.heading));

    context.fillStyle = "rgba(4, 9, 10, 0.44)";
    context.beginPath();
    context.ellipse(
      2 * scale,
      3 * scale,
      bodyLength * 0.58 * scale,
      bodyWidth * 0.82 * scale,
      0,
      0,
      Math.PI * 2,
    );
    context.fill();

    context.fillStyle =
      vehicle.motionState === "queued"
        ? "#dd8062"
        : vehicle.motionState === "stopped"
          ? "#e5a84b"
          : "#72c6cf";
    context.strokeStyle = "rgba(18, 30, 33, 0.9)";
    context.lineWidth = Math.max(0.7, scale * 0.55);
    context.beginPath();
    context.roundRect(
      (-bodyLength / 2) * scale,
      (-bodyWidth / 2) * scale,
      bodyLength * scale,
      bodyWidth * scale,
      2 * scale,
    );
    context.fill();
    context.stroke();

    context.fillStyle = "#24373b";
    context.fillRect(
      -bodyLength * scale * 0.16,
      -bodyWidth * scale * 0.34,
      bodyLength * scale * 0.34,
      bodyWidth * scale * 0.68,
    );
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
