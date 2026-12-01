import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import App from "./App";
import { loadTraces } from "./loadTraces";
import type { Trace } from "./trace";

vi.mock("./loadTraces", () => ({ loadTraces: vi.fn() }));

// 실제 TimelinePanel을 그대로 그리고, 테스트용으로 단계를 바꾸는 버튼과 받은 stepIndex만 덧붙인다.
vi.mock("./panels/TimelinePanel", async (importOriginal) => {
  const original =
    await importOriginal<typeof import("./panels/TimelinePanel")>();
  return {
    TimelinePanel: (props: Parameters<typeof original.TimelinePanel>[0]) => (
      <>
        <original.TimelinePanel {...props} />
        <button onClick={() => props.onStepChange(2)}>테스트: 2단계로</button>
        <output aria-label="테스트: 받은 stepIndex">{props.stepIndex}</output>
      </>
    ),
  };
});

beforeEach(() => {
  // jsdom has no layout engine. The browser test covers actual node placement.
  vi.stubGlobal(
    "ResizeObserver",
    class {
      observe = vi.fn();
      unobserve = vi.fn();
      disconnect = vi.fn();
    },
  );
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.mocked(loadTraces).mockReset();
});

function fakeTrace(id: string, title: string, concept: string): Trace {
  return {
    id,
    title,
    concept,
    graph: { nodes: [{ id: "a", label: "A" }], edges: [] },
    source: "def a(state):\n    return {}\n",
    nodeCode: { a: { startLine: 1, endLine: 2 } },
    initialState: {},
    steps: [0, 1, 2].map((index) => ({
      index,
      activeNodes: ["a"],
      caption: `캡션 ${index}`,
      updates: { a: {} },
      state: {},
    })),
  };
}

const TRACES = [
  fakeTrace("s1", "블로그 글 작성", "개념 하나"),
  fakeTrace("s2", "고객 문의 처리", "개념 둘"),
];

test("renders page heading", async () => {
  vi.mocked(loadTraces).mockResolvedValue(TRACES);
  render(<App />);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(
    "LangGraph 공유 State 시각화",
  );
});

test("shows four dashboard regions", async () => {
  vi.mocked(loadTraces).mockResolvedValue(TRACES);
  render(<App />);
  for (const name of ["그래프", "State", "코드", "타임라인"]) {
    expect(await screen.findByRole("region", { name })).toBeTruthy();
  }
});

test("lists scenarios in dropdown", async () => {
  vi.mocked(loadTraces).mockResolvedValue(TRACES);
  render(<App />);
  const select = await screen.findByRole("combobox", { name: "시나리오" });
  const options = within(select).getAllByRole("option");
  expect(options.map((o) => o.textContent)).toEqual([
    "블로그 글 작성",
    "고객 문의 처리",
  ]);
});

test("shows title and concept of selected scenario", async () => {
  vi.mocked(loadTraces).mockResolvedValue(TRACES);
  render(<App />);
  expect(
    await screen.findByRole("heading", { level: 2, name: "블로그 글 작성" }),
  ).toBeTruthy();
  expect(screen.getByText("개념 하나")).toBeTruthy();

  fireEvent.change(screen.getByRole("combobox", { name: "시나리오" }), {
    target: { value: "s2" },
  });
  expect(
    screen.getByRole("heading", { level: 2, name: "고객 문의 처리" }),
  ).toBeTruthy();
  expect(screen.getByText("개념 둘")).toBeTruthy();
});

test("resets step to 0 on scenario change", async () => {
  vi.mocked(loadTraces).mockResolvedValue(TRACES);
  render(<App />);
  fireEvent.click(
    await screen.findByRole("button", { name: "테스트: 2단계로" }),
  );
  const received = () =>
    screen.getByRole("status", { name: "테스트: 받은 stepIndex" }).textContent;
  expect(received()).toBe("2");

  fireEvent.change(screen.getByRole("combobox", { name: "시나리오" }), {
    target: { value: "s2" },
  });
  expect(received()).toBe("0");
});

test("shows empty message when no traces", async () => {
  vi.mocked(loadTraces).mockResolvedValue([]);
  render(<App />);
  expect(
    await screen.findByText(
      "불러온 시나리오가 없습니다. web/public/traces/를 확인하세요.",
    ),
  ).toBeTruthy();
});
