import type { Trace } from "../trace";

// 자리 표시. 실제 구현은 OPSW-005. props 시그니처는 OPSW-002 Canvas의 계약이므로 바꾸지 않는다.
export function TimelinePanel({
  trace,
  stepIndex,
}: {
  trace: Trace;
  stepIndex: number;
  onStepChange: (stepIndex: number) => void;
}) {
  return (
    <section
      aria-label="타임라인"
      className="flex h-full flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">타임라인</h2>
      <p className="text-sm text-slate-500">OPSW-005에서 구현</p>
      <p className="text-sm text-slate-500">
        단계 {stepIndex + 1} / {trace.steps.length}
      </p>
    </section>
  );
}
