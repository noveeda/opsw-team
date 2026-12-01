import { ReactFlow } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useMemo } from "react";

import type { Trace } from "../trace";
import { getNodeStatuses, layoutGraph } from "./graphView";

const nodeStyles = {
  active: {
    label: "실행 중",
    className: "!border-blue-700 !bg-blue-100 !text-blue-950 !font-semibold",
  },
  completed: {
    label: "실행 완료",
    className: "!border-slate-300 !bg-slate-100 !text-slate-500",
  },
  pending: {
    label: "실행 전",
    className: "!border-slate-400 !bg-white !text-slate-900",
  },
};

export function GraphPanel({
  trace,
  stepIndex,
}: {
  trace: Trace;
  stepIndex: number;
}) {
  const { graph } = trace;
  const { nodes, edges } = useMemo(() => layoutGraph(graph), [graph]);
  const statuses = getNodeStatuses(trace, stepIndex);
  const styledNodes = nodes.map((node) => {
    const style = nodeStyles[statuses[node.id]];
    return {
      ...node,
      className: `grid place-items-center ${style.className}`,
      ariaLabel: `${node.data.label}, ${style.label}`,
    };
  });

  return (
    <section
      aria-label="그래프"
      className="flex h-full min-w-0 flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">그래프</h2>
      <div className="min-h-56 w-full flex-1">
        <ReactFlow
          key={trace.id}
          nodes={styledNodes}
          edges={edges}
          style={{ colorScheme: "light", backgroundColor: "#f8fafc" }}
          fitView
          minZoom={0.1}
          nodesDraggable={false}
          nodesConnectable={false}
          elementsSelectable={false}
          edgesFocusable={false}
          deleteKeyCode={null}
          selectionKeyCode={null}
          zoomOnScroll={false}
          attributionPosition="bottom-right"
        />
      </div>
    </section>
  );
}
