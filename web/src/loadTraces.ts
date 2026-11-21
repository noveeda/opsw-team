import type { Trace } from "./trace";

// 설계상 시나리오는 4개로 고정. 아직 파일이 없는 시나리오는 건너뛴다.
export const SCENARIO_IDS = ["s1", "s2", "s3", "s4"] as const;

async function loadOne(
  fetchFn: typeof fetch,
  url: string,
): Promise<Trace | null> {
  try {
    const response = await fetchFn(url);
    if (!response.ok) return null;
    // Vite 개발 서버는 없는 파일에 index.html(200)을 주므로 JSON 파싱 실패도 "없음"으로 본다.
    return (await response.json()) as Trace;
  } catch {
    return null;
  }
}

export async function loadTraces(
  fetchFn: typeof fetch = fetch,
  baseUrl: string = import.meta.env.BASE_URL,
): Promise<Trace[]> {
  const results = await Promise.all(
    SCENARIO_IDS.map((id) => loadOne(fetchFn, `${baseUrl}traces/${id}.json`)),
  );
  return results.filter((trace): trace is Trace => trace !== null);
}
