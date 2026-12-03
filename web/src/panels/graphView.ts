import { Graph, layout } from "@dagrejs/dagre";
import { MarkerType, Position } from "@xyflow/react";
import type { Edge, Node } from "@xyflow/react";

import type { Step, Trace } from "../trace";

export type NodeStatus = "active" | "completed" | "pending";

const NODE_WIDTH = 116;
const NODE_HEIGHT = 44;

export function getNodeStatuses(
  {
    graph,
    steps,
  }: Pick<Trace, "graph"> & { steps: Pick<Step, "activeNodes">[] },
  stepIndex: number,
): Record<string, NodeStatus> {
  const active = new Set(steps[stepIndex]?.activeNodes);
  const completed = new Set(
    steps.slice(0, Math.max(0, stepIndex)).flatMap((step) => step.activeNodes),
  );

  return Object.fromEntries(
    graph.nodes.map(({ id }) => [
      id,
      active.has(id) ? "active" : completed.has(id) ? "completed" : "pending",
    ]),
  );
}

export function layoutGraph(graph: Trace["graph"]) {
  const diagram = new Graph()
    .setGraph({ rankdir: "LR", ranksep: 64, nodesep: 32 })
    .setDefaultEdgeLabel(() => ({}));

  for (const { id } of graph.nodes) {
    diagram.setNode(id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  }
  for (const { source, target } of graph.edges) {
    diagram.setEdge(source, target);
  }

  layout(diagram);

  const nodes: Node<{ label: string }>[] = graph.nodes.map(({ id, label }) => {
    const { x, y } = diagram.node(id);
    return {
      id,
      type:
        id === "__start__" ? "input" : id === "__end__" ? "output" : "default",
      data: { label },
      position: { x: x - NODE_WIDTH / 2, y: y - NODE_HEIGHT / 2 },
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
      width: NODE_WIDTH,
      height: NODE_HEIGHT,
    };
  });

  const edges: Edge[] = graph.edges.map(
    ({ source, target, conditional, label }, index) => ({
      id: String(index),
      source,
      target,
      label: conditional ? label : undefined,
      type: "smoothstep",
      markerEnd: { type: MarkerType.ArrowClosed, color: "#64748b" },
      style: {
        stroke: "#64748b",
        strokeWidth: 1.5,
        strokeDasharray: conditional ? "5 4" : undefined,
      },
    }),
  );

  return { nodes, edges };
}
