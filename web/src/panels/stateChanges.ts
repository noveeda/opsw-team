import type { Trace } from "../trace";

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function equalJson(first: unknown, second: unknown): boolean {
  if (first === second) return true;

  if (Array.isArray(first) && Array.isArray(second)) {
    return (
      first.length === second.length &&
      first.every((item, index) => equalJson(item, second[index]))
    );
  }

  if (isObject(first) && isObject(second)) {
    const keys = Object.keys(first);
    return (
      keys.length === Object.keys(second).length &&
      keys.every(
        (key) =>
          Object.hasOwn(second, key) && equalJson(first[key], second[key]),
      )
    );
  }

  return false;
}

export function getStateChanges(
  { initialState, steps }: Pick<Trace, "initialState" | "steps">,
  stepIndex: number,
) {
  const state = steps[stepIndex]?.state ?? initialState;
  const previous = steps[stepIndex - 1]?.state ?? initialState;
  const changedFields = new Set(
    Object.keys(state).filter(
      (key) =>
        !Object.hasOwn(previous, key) || !equalJson(state[key], previous[key]),
    ),
  );

  return { state, changedFields };
}
