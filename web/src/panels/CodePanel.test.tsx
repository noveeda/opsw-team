import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import type { Trace } from "../trace";
import { CodePanel } from "./CodePanel";

afterEach(() => {
  cleanup();
  Reflect.deleteProperty(HTMLElement.prototype, "scrollIntoView");
});

test("shows all source lines and scrolls to the first of the active lines", () => {
  const scroll = vi.fn();
  Object.defineProperty(HTMLElement.prototype, "scrollIntoView", {
    configurable: true,
    value: scroll,
  });
  const trace: Trace = {
    id: "s3", title: "병렬", concept: "", graph: { nodes: [], edges: [] },
    source: "# 준비\na = 1\nb = 2\nc = 3",
    nodeCode: {
      a: { startLine: 2, endLine: 2 },
      c: { startLine: 4, endLine: 4 },
    },
    initialState: {},
    steps: [["c", "a"], ["c"]].map((activeNodes, index) => ({
      index, activeNodes, caption: "", updates: {}, state: {},
    })),
  };
  const { rerender } = render(<CodePanel trace={trace} stepIndex={0} />);
  const code = screen.getByRole("region", { name: "코드" });
  const active = () => Array.from(code.querySelectorAll("[data-active-line]"),
    (line) => line.getAttribute("data-active-line"));

  expect(code.querySelectorAll("[data-line]")).toHaveLength(4);
  expect(code.textContent).toContain("# 준비");
  expect(active()).toEqual(["2", "4"]);
  expect(scroll.mock.contexts.at(-1)).toBe(code.querySelector('[data-line="2"]'));

  rerender(<CodePanel trace={trace} stepIndex={1} />);
  expect(active()).toEqual(["4"]);
  expect(scroll.mock.contexts.at(-1)).toBe(code.querySelector('[data-line="4"]'));
});
