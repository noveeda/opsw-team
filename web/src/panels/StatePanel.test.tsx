import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import type { Trace } from "../trace";
import { StatePanel } from "./StatePanel";

afterEach(cleanup);

test("renders the requested snapshot and highlights changes in green", () => {
  const initialState = { inquiry: "문의" };
  const first = { ...initialState, category: "환불" };
  const second = { ...first, response: "접수했습니다." };
  const trace: Trace = {
    id: "s2",
    title: "고객 문의 처리",
    concept: "라우팅",
    graph: { nodes: [], edges: [] },
    source: "",
    nodeCode: {},
    initialState,
    steps: [first, second].map((state, index) => ({
      index,
      activeNodes: ["a"],
      caption: "단계",
      updates: {},
      state,
    })),
  };

  const { rerender } = render(<StatePanel trace={trace} stepIndex={0} />);
  expect(
    screen
      .getByText("category")
      .parentElement?.classList.contains("bg-green-50"),
  ).toBe(true);
  expect(screen.queryByText("response")).toBeNull();

  rerender(<StatePanel trace={trace} stepIndex={1} />);
  expect(
    screen
      .getByText("category")
      .parentElement?.classList.contains("bg-green-50"),
  ).toBe(false);
  expect(
    screen
      .getByText("response")
      .parentElement?.classList.contains("bg-green-50"),
  ).toBe(true);
  expect(screen.getByText('"접수했습니다."')).toBeTruthy();
});
