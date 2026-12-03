import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import type { Trace } from "../trace";
import { CodePanel } from "./CodePanel";

afterEach(() => {
  cleanup();
  Reflect.deleteProperty(HTMLElement.prototype, "scrollIntoView");
  vi.restoreAllMocks();
});

test("shows all source lines and scrolls to the first of the active lines", () => {
  const scroll = vi.fn();
  Object.defineProperty(HTMLElement.prototype, "scrollIntoView", {
    configurable: true,
    value: scroll,
  });
  vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(function (
    this: HTMLElement,
  ) {
    const line = this.dataset.line;
    if (line) return new DOMRect(0, Number(line) * 50, 100, 25);
    return new DOMRect(0, 0, 100, 75);
  });
  vi.spyOn(HTMLElement.prototype, "clientHeight", "get").mockReturnValue(75);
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
  const source = screen.getByLabelText("Python 소스");
  expect(source.scrollTop).toBe(50);

  rerender(<CodePanel trace={trace} stepIndex={1} />);
  expect(active()).toEqual(["4"]);
  expect(source.scrollTop).toBe(200);
  expect(scroll).not.toHaveBeenCalled();
});
