import { expect, test } from "vitest";

import type { Step } from "../trace";
import { getStateChanges } from "./stateChanges";

test("compares step zero to initial state and marks added and changed fields", () => {
  const initialState = { category: null, inquiry: "문의" };
  const state = { category: "환불", inquiry: "문의", response: null };
  const steps: Step[] = [
    { index: 0, activeNodes: ["a"], caption: "분류", updates: {}, state },
  ];

  expect(getStateChanges({ initialState, steps }, 0)).toEqual({
    state,
    changedFields: new Set(["category", "response"]),
  });
});

test("compares nested JSON values with the previous step", () => {
  const initialState = { list: [1, 2] };
  const previous = {
    list: [2, 1],
    details: { first: { yes: true }, second: null },
  };
  const state = {
    list: [1, 2],
    details: { second: null, first: { yes: true } },
  };
  const steps = [previous, state].map((snapshot, index) => ({
    index,
    activeNodes: ["a"],
    caption: "단계",
    updates: {},
    state: snapshot,
  }));

  expect(getStateChanges({ initialState, steps }, 1)).toEqual({
    state,
    changedFields: new Set(["list"]),
  });
});
