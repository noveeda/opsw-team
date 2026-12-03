import type { Trace } from "../trace";

export function TimelinePanel({
  trace,
  stepIndex,
  onStepChange,
  playing,
  onTogglePlayback,
  speed,
  onSpeedChange,
}: {
  trace: Trace;
  stepIndex: number;
  onStepChange: (stepIndex: number) => void;
  playing: boolean;
  onTogglePlayback: () => void;
  speed: number;
  onSpeedChange: (speed: number) => void;
}) {
  const lastStep = Math.max(0, trace.steps.length - 1);
  const buttonStyle = "rounded border border-slate-300 px-3 py-1 disabled:opacity-50";
  return (
    <section
      aria-label="타임라인"
      className="flex h-full flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">타임라인</h2>
      <p className="text-sm" aria-live="polite">{trace.steps[stepIndex]?.caption}</p>
      <input
        aria-label="진행 단계"
        aria-valuetext={`단계 ${trace.steps.length ? stepIndex + 1 : 0} / ${trace.steps.length}`}
        type="range"
        min={0}
        max={lastStep}
        value={stepIndex}
        disabled={lastStep === 0}
        onChange={(event) => onStepChange(event.currentTarget.valueAsNumber)}
      />
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" className={buttonStyle} aria-label="첫 단계" disabled={stepIndex === 0} onClick={() => onStepChange(0)}>⏮</button>
        <button type="button" className={buttonStyle} aria-label="이전 단계" disabled={stepIndex === 0} onClick={() => onStepChange(stepIndex - 1)}>◀</button>
        <button type="button" className={buttonStyle} aria-label={playing ? "일시정지" : "재생"} disabled={stepIndex === lastStep} onClick={onTogglePlayback}>{playing ? "⏸" : "▶"}</button>
        <button type="button" className={buttonStyle} aria-label="다음 단계" disabled={stepIndex === lastStep} onClick={() => onStepChange(stepIndex + 1)}>→</button>
        <button type="button" className={buttonStyle} aria-label="마지막 단계" disabled={stepIndex === lastStep} onClick={() => onStepChange(lastStep)}>⏭</button>
        <label className="flex items-center gap-2 text-sm">
          재생 속도
          <select className={buttonStyle} value={speed} onChange={(event) => onSpeedChange(Number(event.currentTarget.value))}>
            <option value={0.5}>0.5x</option>
            <option value={1}>1x</option>
            <option value={2}>2x</option>
          </select>
        </label>
      </div>
      <p className="text-sm text-slate-500">
        단계 {trace.steps.length ? stepIndex + 1 : 0} / {trace.steps.length}
      </p>
    </section>
  );
}
