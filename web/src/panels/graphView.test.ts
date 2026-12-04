import { expect, test } from "vitest";

import parallelTrace from "../../public/traces/s3.json";
import reviewTrace from "../../public/traces/s4.json";
import type { Trace } from "../trace";
import { getNodeStatuses, layoutGraph } from "./graphView";

test("marks every parallel node active and unvisited nodes pending", () => {
  expect(getNodeStatuses(parallelTrace, 0)).toMatchObject({
    flight: "active",
    food: "active",
    hotel: "active",
    gather: "pending",
  });
  expect(getNodeStatuses(parallelTrace, 1)).toMatchObject({
    flight: "completed",
    food: "completed",
    hotel: "completed",
    gather: "active",
  });
});

test("a repeated node is active again and rewinding removes later history", () => {
  const step = parallelTrace.steps[0];
  const trace = {
    graph: parallelTrace.graph,
    steps: ["flight", "hotel", "flight", "gather"].map((node, index) => ({
      ...step,
      index,
      activeNodes: [node],
    })),
  };
  expect(getNodeStatuses(trace, 2)).toMatchObject({
    flight: "active",
    hotel: "completed",
    gather: "pending",
  });
  expect(getNodeStatuses(trace, 0)).toMatchObject({
    flight: "active",
    hotel: "pending",
  });
});

test("lays out graph nodes and retains conditional edge labels and dashes", () => {
  const graph: Trace["graph"] = {
    nodes: [
      { id: "classify", label: "분류" },
      { id: "refund", label: "환불" },
      { id: "__end__", label: "END" },
    ],
    edges: [
      {
        source: "classify",
        target: "refund",
        conditional: true,
        label: "환불",
      },
      { source: "refund", target: "__end__", conditional: false, label: null },
    ],
  };

  const { nodes, edges } = layoutGraph(graph);
  expect(nodes.map((node) => node.data.label)).toEqual(["분류", "환불", "END"]);
  expect(
    nodes.every(
      ({ position }) =>
        Number.isFinite(position.x) && Number.isFinite(position.y),
    ),
  ).toBe(true);
  expect(nodes[0].position.x).toBeLessThan(nodes[1].position.x);
  expect(nodes[1].position.x).toBeLessThan(nodes[2].position.x);

  expect(edges[0]).toMatchObject({
    source: "classify",
    target: "refund",
    label: "환불",
    style: { strokeDasharray: expect.any(String) },
  });
  expect(edges[1].style?.strokeDasharray).toBeUndefined();
});

test("separates parallel nodes and places all edges in a cyclic graph", () => {
  const parallel = layoutGraph(parallelTrace.graph);
  const byId = new Map(parallel.nodes.map((node) => [node.id, node.position]));
  const branch = ["flight", "food", "hotel"].map((id) => byId.get(id));
  expect(new Set(branch.map((position) => position?.x)).size).toBe(1);
  expect(new Set(branch.map((position) => position?.y)).size).toBe(3);

  const cycle = layoutGraph({
    nodes: [
      { id: "writer", label: "작성자" },
      { id: "reviewer", label: "비평가" },
    ],
    edges: [
      { source: "writer", target: "reviewer", conditional: false, label: null },
      {
        source: "reviewer",
        target: "writer",
        conditional: true,
        label: "수정",
      },
    ],
  });
  expect(cycle.nodes[0].position).not.toEqual(cycle.nodes[1].position);
  expect(cycle.edges).toHaveLength(2);
});

test("highlights the writer and reviewer again when replaying the review trace", () => {
  for (const [stepIndex, { activeNodes }] of reviewTrace.steps.entries()) {
    const [activeNode] = activeNodes;
    const otherNode = activeNode === "writer" ? "reviewer" : "writer";
    expect(getNodeStatuses(reviewTrace, stepIndex)).toMatchObject({
      [activeNode]: "active",
      [otherNode]: stepIndex === 0 ? "pending" : "completed",
    });
  }
});
