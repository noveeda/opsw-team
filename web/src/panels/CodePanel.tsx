import type { Trace } from "../trace";

// 자리 표시. 실제 구현은 OPSW-005. props 시그니처는 OPSW-002 Canvas의 계약이므로 바꾸지 않는다.
export function CodePanel({
  trace,
  stepIndex,
}: {
  trace: Trace;
  stepIndex: number;
}) {
  return (
    <section
      aria-label="코드"
      className="flex h-full flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">코드</h2>
      <p className="text-sm text-slate-500">OPSW-005에서 구현</p>
      <p className="text-sm text-slate-500">
        {trace.source.split("\n").length}줄 · 단계 {stepIndex + 1}
      </p>
    </section>
  );
}
