import { Highlight, themes } from "prism-react-renderer";
import { useEffect, useRef } from "react";

import type { Trace } from "../trace";

export function CodePanel({
  trace,
  stepIndex,
}: {
  trace: Trace;
  stepIndex: number;
}) {
  const source = useRef<HTMLDivElement>(null);
  const firstActiveLine = useRef<HTMLDivElement>(null);
  const spans = (trace.steps[stepIndex]?.activeNodes ?? [])
    .flatMap((id) => Object.hasOwn(trace.nodeCode, id) ? [trace.nodeCode[id]] : []);
  const firstLine = Math.min(...spans.map(({ startLine }) => startLine));

  useEffect(() => {
    const viewport = source.current;
    const line = firstActiveLine.current;
    if (!viewport || !line) return;

    const top = viewport.getBoundingClientRect().top + viewport.clientTop;
    const bottom = top + viewport.clientHeight;
    const bounds = line.getBoundingClientRect();
    if (bounds.top < top) viewport.scrollTop += bounds.top - top;
    else if (bounds.bottom > bottom) viewport.scrollTop += bounds.bottom - bottom;
  }, [trace, stepIndex]);

  return (
    <section
      aria-label="코드"
      className="flex h-full flex-col gap-2 rounded-lg border border-slate-300 bg-white p-4"
    >
      <h2 className="font-semibold">코드</h2>
      <Highlight code={trace.source} language="python" theme={themes.github}>
        {({ className, style, tokens, getLineProps, getTokenProps }) => (
          <div ref={source} aria-label="Python 소스" tabIndex={0} className={`${className} min-h-0 max-h-72 overflow-auto rounded border border-slate-200 p-2 font-mono text-sm whitespace-pre`} style={style}>
            {tokens.map((line, index) => {
              const number = index + 1;
              const active = spans.some(({ startLine, endLine }) => number >= startLine && number <= endLine);
              const { className: lineClass, ...lineProps } = getLineProps({ line });
              return (
                <div
                  {...lineProps}
                  key={number}
                  ref={number === firstLine ? firstActiveLine : undefined}
                  data-line={number}
                  data-active-line={active ? number : undefined}
                  className={`${lineClass} min-w-max ${active ? "bg-blue-100" : ""}`}
                >
                  <span aria-hidden="true" className="mr-3 inline-block w-8 select-none text-right text-slate-500">{number}</span>
                  {active && <span className="sr-only">실행 중 </span>}
                  {line.map((token, tokenIndex) => <span key={tokenIndex} {...getTokenProps({ token })} />)}
                </div>
              );
            })}
          </div>
        )}
      </Highlight>
    </section>
  );
}
