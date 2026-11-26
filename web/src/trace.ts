// trace JSON 타입. 원본 형식은 trace_schema/trace.schema.json 이며, 필드 이름을 정확히 맞춘다.

export type GraphNode = {
  id: string;
  label: string;
};

export type GraphEdge = {
  source: string;
  target: string;
  conditional: boolean;
  label: string | null;
};

export type NodeCodeSpan = {
  startLine: number;
  endLine: number;
};

export type Step = {
  index: number;
  activeNodes: string[];
  caption: string;
  updates: Record<string, Record<string, unknown>>;
  state: Record<string, unknown>;
};

export type Trace = {
  id: string;
  title: string;
  concept: string;
  graph: { nodes: GraphNode[]; edges: GraphEdge[] };
  source: string;
  nodeCode: Record<string, NodeCodeSpan>;
  initialState: Record<string, unknown>;
  steps: Step[];
};

// 타입의 키 목록. 키가 빠지거나 남으면 컴파일 오류가 나고, 테스트가 스키마 required와 비교한다.
export const TRACE_KEYS: Record<keyof Trace, true> = {
  id: true,
  title: true,
  concept: true,
  graph: true,
  source: true,
  nodeCode: true,
  initialState: true,
  steps: true,
};

export const STEP_KEYS: Record<keyof Step, true> = {
  index: true,
  activeNodes: true,
  caption: true,
  updates: true,
  state: true,
};
