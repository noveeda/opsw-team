import { expect, test } from "vitest";

import { loadTraces } from "./loadTraces";

type FakeResponse = { status: number; body: string };

// 경로 → 응답 표를 받아 fetch처럼 동작하는 함수를 만든다. 요청한 경로는 requested에 쌓인다.
function fakeFetch(
  routes: Record<string, FakeResponse>,
  delays: Record<string, number> = {},
) {
  const requested: string[] = [];
  const fetchFn = (async (input: RequestInfo | URL) => {
    const url = String(input);
    requested.push(url);
    await new Promise((resolve) => setTimeout(resolve, delays[url] ?? 0));
    const route = routes[url] ?? { status: 404, body: "Not Found" };
    return new Response(route.body, { status: route.status });
  }) as typeof fetch;
  return { fetchFn, requested };
}

const trace = (id: string) =>
  JSON.stringify({ id, title: `제목 ${id}`, steps: [] });

test("loads traces in SCENARIO_IDS order", async () => {
  const { fetchFn } = fakeFetch(
    {
      "/traces/s1.json": { status: 200, body: trace("s1") },
      "/traces/s2.json": { status: 200, body: trace("s2") },
    },
    { "/traces/s1.json": 20 }, // s1 응답이 더 늦게 와도 순서는 s1, s2
  );
  const traces = await loadTraces(fetchFn, "/");
  expect(traces.map((t) => t.id)).toEqual(["s1", "s2"]);
});

test("skips missing traces", async () => {
  const { fetchFn } = fakeFetch({
    "/traces/s1.json": { status: 200, body: trace("s1") },
  });
  const traces = await loadTraces(fetchFn, "/");
  expect(traces.map((t) => t.id)).toEqual(["s1"]);
});

test("skips html fallback", async () => {
  const { fetchFn } = fakeFetch({
    "/traces/s1.json": { status: 200, body: trace("s1") },
    "/traces/s2.json": { status: 200, body: "<!doctype html><html></html>" },
  });
  const traces = await loadTraces(fetchFn, "/");
  expect(traces.map((t) => t.id)).toEqual(["s1"]);
});

test("uses base url", async () => {
  const { fetchFn, requested } = fakeFetch({});
  await loadTraces(fetchFn, "/opsw-team/");
  expect(requested).toContain("/opsw-team/traces/s1.json");
});

test("returns empty when nothing loads", async () => {
  const { fetchFn } = fakeFetch({});
  expect(await loadTraces(fetchFn, "/")).toEqual([]);
});
