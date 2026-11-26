import { expect, test } from "vitest";

import schema from "../../trace_schema/trace.schema.json";
import sampleText from "../public/traces/s1.json?raw";
import { STEP_KEYS, TRACE_KEYS, type Trace } from "./trace";

test("trace keys match schema required", () => {
  expect(Object.keys(TRACE_KEYS).sort()).toEqual([...schema.required].sort());
});

test("step keys match schema required", () => {
  expect(Object.keys(STEP_KEYS).sort()).toEqual(
    [...schema.properties.steps.items.required].sort(),
  );
});

test("sample trace is usable as Trace", () => {
  // 앱이 fetch로 받는 것과 같은 방식(문자열 → JSON.parse)으로 다룬다.
  // 형식 자체는 키 목록 테스트(위)와 trace_schema 검증기가 확인한다.
  const trace: Trace = JSON.parse(sampleText);
  expect(trace.id).toBe("s1");
  expect(trace.steps.length).toBe(3);
  expect(trace.steps[0].activeNodes).toEqual(["researcher"]);
});
