import type { Trace } from "../trace";
import { getStateChanges } from "./stateChanges";

export function StatePanel({
  trace,
  stepIndex,
}: {
  trace: Trace;
  stepIndex: number;
}) {
  const { state, changedFields } = getStateChanges(trace, stepIndex);
  const fields = Object.entries(state);

  return (
    <section
      aria-label="State"
      className="flex h-full min-w-0 flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">공유 State</h2>
      {fields.length === 0 ? (
        <p className="text-sm text-slate-600">표시할 필드가 없습니다.</p>
      ) : (
        <dl className="space-y-2">
          {fields.map(([key, value]) => (
            <div
              key={key}
              className={
                changedFields.has(key)
                  ? "rounded border border-green-300 bg-green-50 px-3 py-2 text-green-900"
                  : "rounded border border-slate-200 bg-slate-50 px-3 py-2"
              }
            >
              <dt className="font-mono text-sm font-semibold break-all">
                {key}
              </dt>
              <dd className="font-mono text-sm break-words whitespace-pre-wrap">
                {changedFields.has(key) && (
                  <span className="sr-only">변경됨 </span>
                )}
                {JSON.stringify(value, null, 2)}
              </dd>
            </div>
          ))}
        </dl>
      )}
    </section>
  );
}
