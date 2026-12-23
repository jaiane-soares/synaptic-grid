import { CameraState, getCameraScale, projectPoint } from "./camera";
import { BLOCK_ORIGINS, BLOCK_SIZE } from "./CityLayout";
import type { SceneRenderItem } from "./SceneRenderItem";

type Tree = {
  x: number;
  y: number;
  size: number;
  color: string;
};

export class EnvironmentRenderer {
  private trees: Tree[] = [
    { x: 49, y: 29, size: 5, color: "#73936d" },
    { x: 29, y: 50, size: 4, color: "#638566" },
    { x: 149, y: 29, size: 6, color: "#769773" },
    { x: 129, y: 50, size: 4, color: "#64866a" },
    { x: 49, y: 129, size: 5, color: "#6b906b" },
    { x: 29, y: 150, size: 6, color: "#7a9a70" },
    { x: 149, y: 129, size: 4, color: "#6d8d68" },
    { x: 129, y: 150, size: 5, color: "#78976f" },
  ];

  getRenderItems(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
  ): SceneRenderItem[] {
    const scale = getCameraScale(camera, width, height);
    const treeItems = this.trees.map((tree) => ({
      depth: tree.x + tree.y,
      draw: () => this.drawTree(context, width, height, camera, scale, tree),
    }));
    const lightItems = this.getStreetLightPositions().map(([x, y]) => ({
      depth: x + y,
      draw: () => this.drawStreetLight(context, width, height, camera, scale, x, y),
    }));
    return [...treeItems, ...lightItems];
  }

  private drawTree(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    scale: number,
    tree: Tree,
  ) {
    const base = projectPoint(tree.x, tree.y, camera, width, height);
    const trunkHeight = 7 * scale;
    const canopyY = base.y - trunkHeight - tree.size * scale * 0.6;

    context.fillStyle = "rgba(8, 15, 13, 0.35)";
    context.beginPath();
    context.ellipse(base.x + 3 * scale, base.y + scale, tree.size * scale, 2.8 * scale, 0, 0, Math.PI * 2);
    context.fill();

    context.fillStyle = "#705d49";
    context.fillRect(base.x - 1 * scale, base.y - trunkHeight, 2 * scale, trunkHeight);

    context.fillStyle = tree.color;
    context.beginPath();
    context.ellipse(base.x, canopyY, tree.size * scale, tree.size * 0.72 * scale, 0, 0, Math.PI * 2);
    context.fill();
    context.fillStyle = "rgba(177, 197, 137, 0.48)";
    context.beginPath();
    context.ellipse(
      base.x - tree.size * 0.2 * scale,
      canopyY - tree.size * 0.16 * scale,
      tree.size * 0.52 * scale,
      tree.size * 0.26 * scale,
      -0.3,
      0,
      Math.PI * 2,
    );
    context.fill();
  }

  private getStreetLightPositions(): [number, number][] {
    return BLOCK_ORIGINS.flatMap((x) =>
      BLOCK_ORIGINS.flatMap((y): [number, number][] => [
        [x + BLOCK_SIZE - 4, y + 4],
        [x + 4, y + BLOCK_SIZE - 4],
      ]),
    );
  }

  private drawStreetLight(
    context: CanvasRenderingContext2D,
    width: number,
    height: number,
    camera: CameraState,
    scale: number,
    x: number,
    y: number,
  ) {
    const base = projectPoint(x, y, camera, width, height);
    const heightPx = 10 * scale;
    context.fillStyle = "rgba(5, 10, 11, 0.34)";
    context.beginPath();
    context.ellipse(base.x, base.y + scale, 2.4 * scale, 1.2 * scale, 0, 0, Math.PI * 2);
    context.fill();
    context.strokeStyle = "#819092";
    context.lineWidth = Math.max(1, scale * 0.6);
    context.beginPath();
    context.moveTo(base.x, base.y);
    context.lineTo(base.x, base.y - heightPx);
    context.lineTo(base.x + 2.5 * scale, base.y - heightPx);
    context.stroke();
    context.fillStyle = "#e3d19c";
    context.beginPath();
    context.arc(base.x + 2.5 * scale, base.y - heightPx, 1.8 * scale, 0, Math.PI * 2);
    context.fill();
  }
}
