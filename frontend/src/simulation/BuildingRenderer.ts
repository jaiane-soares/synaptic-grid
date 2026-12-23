import { CameraState, getCameraScale, projectPoint } from "./camera";
import { BLOCK_ORIGINS } from "./CityLayout";
import type { SceneRenderItem } from "./SceneRenderItem";

type BuildingStyle = "residential" | "commercial" | "office";

type Building = {
  x: number;
  y: number;
  width: number;
  depth: number;
  height: number;
  style: BuildingStyle;
  roof: string;
};

const WALL_COLORS: Record<BuildingStyle, [string, string]> = {
  residential: ["#927d68", "#6f6052"],
  commercial: ["#62817e", "#496360"],
  office: ["#6e8392", "#4d606d"],
};

export class BuildingRenderer {
  private buildings: Building[] = [
    { x: BLOCK_ORIGINS[0] + 4, y: BLOCK_ORIGINS[0] + 4, width: 20, depth: 19, height: 66, style: "residential", roof: "#b69b76" },
    { x: BLOCK_ORIGINS[0] + 28, y: BLOCK_ORIGINS[0] + 27, width: 20, depth: 19, height: 40, style: "commercial", roof: "#76a6a0" },
    { x: BLOCK_ORIGINS[1] + 4, y: BLOCK_ORIGINS[0] + 4, width: 22, depth: 20, height: 100, style: "office", roof: "#9cb3bd" },
    { x: BLOCK_ORIGINS[1] + 29, y: BLOCK_ORIGINS[0] + 27, width: 19, depth: 19, height: 60, style: "residential", roof: "#a8826b" },
    { x: BLOCK_ORIGINS[0] + 4, y: BLOCK_ORIGINS[1] + 4, width: 20, depth: 20, height: 52, style: "commercial", roof: "#c5a67c" },
    { x: BLOCK_ORIGINS[0] + 28, y: BLOCK_ORIGINS[1] + 29, width: 20, depth: 19, height: 88, style: "office", roof: "#7f9ca8" },
    { x: BLOCK_ORIGINS[1] + 4, y: BLOCK_ORIGINS[1] + 4, width: 22, depth: 19, height: 74, style: "residential", roof: "#9e8d70" },
    { x: BLOCK_ORIGINS[1] + 29, y: BLOCK_ORIGINS[1] + 29, width: 19, depth: 19, height: 44, style: "commercial", roof: "#75978d" },
  ];

  getRenderItems(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ): SceneRenderItem[] {
    return this.buildings.map((building) => ({
      depth: building.x + building.y + (building.width + building.depth) / 2,
      draw: () => this.drawBuilding(context, width, height, camera, building),
    }));
  }

  private drawBuilding(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    building: Building,
  ) {
    const scale = getCameraScale(camera, width, height);
    const base = [
      projectPoint(building.x, building.y, camera, width, height),
      projectPoint(building.x + building.width, building.y, camera, width, height),
      projectPoint(building.x + building.width, building.y + building.depth, camera, width, height),
      projectPoint(building.x, building.y + building.depth, camera, width, height),
    ];
    const lift = building.height * scale;
    const top = base.map((point) => ({ x: point.x, y: point.y - lift }));

    this.drawShadow(context, base, scale);
    this.drawFacade(context, [base[1], base[2], top[2], top[1]], WALL_COLORS[building.style][0]);
    this.drawFacade(context, [base[2], base[3], top[3], top[2]], WALL_COLORS[building.style][1]);
    this.drawWindows(context, [base[1], base[2], top[2], top[1]], building.height, scale);
    this.drawWindows(context, [base[2], base[3], top[3], top[2]], building.height, scale);
    this.drawDoor(context, [base[2], base[3], top[3], top[2]], building, scale);
    this.drawRoof(context, top, building, scale);
  }

  private drawDoor(
    context: CanvasRenderingContext2D,
    face: { x: number; y: number }[],
    building: Building,
    scale: number,
  ) {
    const interpolate = (
      start: { x: number; y: number },
      end: { x: number; y: number },
      amount: number,
    ) => ({
      x: start.x + (end.x - start.x) * amount,
      y: start.y + (end.y - start.y) * amount,
    });
    const pointAt = (horizontal: number, vertical: number) => {
      const bottom = interpolate(face[0], face[1], horizontal);
      const top = interpolate(face[3], face[2], horizontal);
      return interpolate(bottom, top, vertical);
    };
    const left = pointAt(0.39, 0);
    const right = pointAt(0.61, 0);
    const upperRight = pointAt(0.61, Math.min(0.34, 8 / building.height));
    const upperLeft = pointAt(0.39, Math.min(0.34, 8 / building.height));
    const door = [left, right, upperRight, upperLeft];

    context.beginPath();
    context.moveTo(door[0].x, door[0].y);
    door.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = building.style === "commercial" ? "#35423f" : "#493b32";
    context.fill();
    context.strokeStyle = "rgba(224, 207, 165, 0.55)";
    context.lineWidth = Math.max(0.7, scale * 0.45);
    context.stroke();

    const handle = pointAt(0.57, Math.min(0.17, 4 / building.height));
    context.fillStyle = "#d4bd82";
    context.beginPath();
    context.arc(handle.x, handle.y, Math.max(0.7, scale * 0.55), 0, Math.PI * 2);
    context.fill();
  }

  private drawShadow(
    context: CanvasRenderingContext2D,
    base: { x: number; y: number }[],
    scale: number,
  ) {
    context.beginPath();
    context.moveTo(base[0].x + 5 * scale, base[0].y + 4 * scale);
    base.slice(1).forEach((point) => context.lineTo(point.x + 5 * scale, point.y + 4 * scale));
    context.closePath();
    context.fillStyle = "rgba(0, 0, 0, 0.3)";
    context.fill();
  }

  private drawFacade(
    context: CanvasRenderingContext2D,
    points: { x: number; y: number }[],
    color: string,
  ) {
    context.beginPath();
    context.moveTo(points[0].x, points[0].y);
    points.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = color;
    context.fill();
    context.strokeStyle = "rgba(17, 28, 31, 0.55)";
    context.lineWidth = 1;
    context.stroke();
  }

  private drawWindows(
    context: CanvasRenderingContext2D,
    face: { x: number; y: number }[],
    height: number,
    scale: number,
  ) {
    const floorCount = Math.max(2, Math.floor(height / 16));
    const columnCount = 3;
    const bottomStart = face[0];
    const bottomEnd = face[1];
    const topEnd = face[2];
    const topStart = face[3];
    const interpolate = (
      start: { x: number; y: number },
      end: { x: number; y: number },
      amount: number,
    ) => ({
      x: start.x + (end.x - start.x) * amount,
      y: start.y + (end.y - start.y) * amount,
    });

    for (let floor = 0; floor < floorCount; floor += 1) {
      const lower = 0.15 + (floor / floorCount) * 0.75;
      const upper = lower + Math.min(0.1, 2.8 * scale / (height * scale));
      for (let column = 0; column < columnCount; column += 1) {
        const from = 0.12 + (column / columnCount) * 0.72;
        const to = from + 0.15;
        const pointAt = (u: number, v: number) => {
          const low = interpolate(bottomStart, bottomEnd, u);
          const high = interpolate(topStart, topEnd, u);
          return interpolate(low, high, v);
        };
        const window = [pointAt(from, lower), pointAt(to, lower), pointAt(to, upper), pointAt(from, upper)];

        context.beginPath();
        context.moveTo(window[0].x, window[0].y);
        window.slice(1).forEach((point) => context.lineTo(point.x, point.y));
        context.closePath();
        context.fillStyle = (floor + column) % 4 === 0 ? "#e5c994" : "#263b43";
        context.fill();
        context.strokeStyle = "rgba(211, 221, 208, 0.2)";
        context.lineWidth = Math.max(0.6, scale * 0.35);
        context.stroke();
      }
    }
  }

  private drawRoof(
    context: CanvasRenderingContext2D,
    roof: { x: number; y: number }[],
    building: Building,
    scale: number,
  ) {
    context.beginPath();
    context.moveTo(roof[0].x, roof[0].y);
    roof.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = building.roof;
    context.fill();
    context.strokeStyle = "rgba(227, 236, 220, 0.45)";
    context.lineWidth = Math.max(0.8, scale * 0.5);
    context.stroke();

    const center = roof.reduce(
      (point, next) => ({ x: point.x + next.x / 4, y: point.y + next.y / 4 }),
      { x: 0, y: 0 },
    );
    if (building.style === "office") {
      context.fillStyle = "#485a60";
      context.fillRect(center.x - 4 * scale, center.y - 3 * scale, 8 * scale, 6 * scale);
      context.fillStyle = "rgba(214, 230, 225, 0.6)";
      context.fillRect(center.x - 3 * scale, center.y - 2 * scale, 6 * scale, 1 * scale);
    } else if (building.style === "commercial") {
      context.fillStyle = "#465951";
      context.fillRect(center.x - 3 * scale, center.y - 2 * scale, 6 * scale, 4 * scale);
    } else {
      context.strokeStyle = "rgba(42, 48, 47, 0.45)";
      context.lineWidth = Math.max(0.8, scale * 0.55);
      context.beginPath();
      context.moveTo(roof[0].x + (roof[1].x - roof[0].x) * 0.5, roof[0].y + (roof[1].y - roof[0].y) * 0.5);
      context.lineTo(roof[3].x + (roof[2].x - roof[3].x) * 0.5, roof[3].y + (roof[2].y - roof[3].y) * 0.5);
      context.stroke();
    }
  }
}
