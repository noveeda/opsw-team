import { useEffect, useState } from "react";

import { loadTraces } from "./loadTraces";
import { CodePanel } from "./panels/CodePanel";
import { GraphPanel } from "./panels/GraphPanel";
import { StatePanel } from "./panels/StatePanel";
import { TimelinePanel } from "./panels/TimelinePanel";
import type { Trace } from "./trace";

export default function App() {
  // 재생 상태는 이 컴포넌트 한 곳에서만 관리하고 패널에는 props로 내려준다 (AGENTS.md 5절).
  const [traces, setTraces] = useState<Trace[] | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [stepIndex, setStepIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);

  useEffect(() => {
    let cancelled = false;
    loadTraces().then((loaded) => {
      if (cancelled) return;
      setTraces(loaded);
      setSelectedId(loaded[0]?.id ?? "");
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const selected = traces?.find((trace) => trace.id === selectedId);
  const lastStep = Math.max(0, (selected?.steps.length ?? 0) - 1);

  useEffect(() => {
    if (!playing || stepIndex >= lastStep) return;
    const next = stepIndex + 1;
    const timer = window.setTimeout(() => {
      setStepIndex(next);
      if (next === lastStep) setPlaying(false);
    }, 1000 / speed);
    return () => window.clearTimeout(timer);
  }, [playing, stepIndex, lastStep, speed]);

  function changeStep(index: number) {
    const next = Math.min(lastStep, Math.max(0, index));
    setStepIndex(next);
    if (next === lastStep) setPlaying(false);
  }

  function selectScenario(id: string) {
    setSelectedId(id);
    setStepIndex(0);
    setPlaying(false);
  }

  return (
    <main className="flex min-h-screen flex-col gap-4 md:h-dvh bg-slate-50 p-4 text-slate-900">
      <header className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <h1 className="text-xl font-bold">LangGraph 공유 State 시각화</h1>
        {traces && traces.length > 0 && (
          <label className="flex items-center gap-2 text-sm">
            시나리오
            <select
              className="rounded border border-slate-300 bg-white px-2 py-1"
              value={selectedId}
              onChange={(event) => selectScenario(event.target.value)}
            >
              {traces.map((trace) => (
                <option key={trace.id} value={trace.id}>
                  {trace.title}
                </option>
              ))}
            </select>
          </label>
        )}
        {selected && (
          <div className="flex items-baseline gap-3">
            <h2 className="text-lg font-semibold">{selected.title}</h2>
            <p className="text-sm text-slate-600">{selected.concept}</p>
          </div>
        )}
      </header>

      {traces === null && <p>시나리오를 불러오는 중…</p>}
      {traces?.length === 0 && (
        <p>불러온 시나리오가 없습니다. web/public/traces/를 확인하세요.</p>
      )}

      {selected && (
        <div className="grid flex-1 grid-cols-3 grid-rows-[minmax(16rem,auto)_auto_minmax(10rem,1fr)] gap-4 md:min-h-0 md:grid-rows-[minmax(16rem,auto)_auto_minmax(6rem,1fr)]">
          <div className="col-span-2">
            <GraphPanel trace={selected} stepIndex={stepIndex} />
          </div>
          <div>
            <StatePanel trace={selected} stepIndex={stepIndex} />
          </div>
          <div className="col-span-3">
            <TimelinePanel
              trace={selected}
              stepIndex={stepIndex}
              onStepChange={changeStep}
              playing={playing}
              onTogglePlayback={() => setPlaying(!playing && stepIndex < lastStep)}
              speed={speed}
              onSpeedChange={setSpeed}
            />
          </div>
          <div className="col-span-3">
            <CodePanel trace={selected} stepIndex={stepIndex} />
          </div>
        </div>
      )}
    </main>
  );
}
