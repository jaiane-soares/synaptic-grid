import { CameraState, projectPoint } from "./camera";

type Building = {
  x: number;
  y: number;
  width: number;
  depth: number;
  height: number;
  accent: string;
};

export class BuildingRenderer {
  private buildings: Building[] = [
    { x: 42, y: 42, width: 32, depth: 26, height: 28, accent: "#7fb0a8" },
    { x: 142, y: 48, width: 38, depth: 20, height: 42, accent: "#8c9cae" },
    { x: 48, y: 142, width: 28, depth: 34, height: 36, accent: "#bd9e78" },
    { x: 144, y: 144, width: 36, depth: 30, height: 24, accent: "#7d9a72" },
  ];

  draw(context: CanvasRenderingContext2D, width: number, height: number, camera: CameraState) {
    const sorted = [...this.buildings].sort((a, b) => a.x + a.y - (b.x + b.y));
    sorted.forEach((building) => this.drawBuilding(context, width, height, camera, building));
  }

  private drawBuilding(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    building: Building,
  ) {
    const base = [
      projectPoint(building.x, building.y, camera, width, height),
      projectPoint(building.x + building.width, building.y, camera, width, height),
      projectPoint(building.x + building.width, building.y + building.depth, camera, width, height),
      projectPoint(building.x, building.y + building.depth, camera, width, height),
    ];
    const lift = building.height * camera.zoom;
    const top = base.map((point) => ({ x: point.x, y: point.y - lift }));

    context.beginPath();
    context.moveTo(base[1].x, base[1].y);
    context.lineTo(base[2].x, base[2].y);
    context.lineTo(top[2].x, top[2].y);
    context.lineTo(top[1].x, top[1].y);
    context.closePath();
    context.fillStyle = "#36484d";
    context.fill();

    context.beginPath();
    context.moveTo(base[2].x, base[2].y);
    context.lineTo(base[3].x, base[3].y);
    context.lineTo(top[3].x, top[3].y);
    context.lineTo(top[2].x, top[2].y);
    context.closePath();
    context.fillStyle = "#26383c";
    context.fill();

    context.beginPath();
    context.moveTo(top[0].x, top[0].y);
    top.slice(1).forEach((point) => context.lineTo(point.x, point.y));
    context.closePath();
    context.fillStyle = building.accent;
    context.fill();
    context.strokeStyle = "rgba(214, 229, 225, 0.32)";
    context.stroke();

    top.forEach((point) => {
      context.fillStyle = "rgba(232, 244, 232, 0.45)";
      context.fillRect(point.x - 1.5, point.y - 1.5, 3, 3);
    });
  }
}
