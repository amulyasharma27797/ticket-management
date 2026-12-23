import { useCallback, useEffect, useState } from "react";

import {
  FLOW_EXAMPLES,
  LAYER_COLORS,
  layerLabel,
  type FlowExampleId,
  type FlowMode,
} from "./chaserFlowContent";
import ChaserFlowsDocChat from "./ChaserFlowsDocChat";

function BrainHero({ lit }: { lit: boolean }) {
  return (
    <div className="relative mx-auto flex h-36 w-36 items-center justify-center sm:h-40 sm:w-40">
      <div
        className={`absolute inset-0 rounded-full bg-gradient-to-br from-violet-500/30 via-sky-400/30 to-indigo-600/30 blur-2xl transition duration-500 ${
          lit ? "scale-110 opacity-100" : "opacity-60"
        }`}
      />
      <div className="absolute h-28 w-28 animate-spin rounded-full border border-dashed border-sky-400/50 sm:h-32 sm:w-32 [animation-duration:20s]" />
      <span className="relative text-5xl sm:text-6xl" aria-hidden>
        🧠
      </span>
    </div>
  );
}

export default function ChaserFlowExplorer() {
  const [mode, setMode] = useState<FlowMode>("layman");
  const [exampleId, setExampleId] = useState<FlowExampleId>("rag");
  const [stepIndex, setStepIndex] = useState(0);
  const [touring, setTouring] = useState(false);
  const [celebrate, setCelebrate] = useState(false);

  const example = FLOW_EXAMPLES.find((e) => e.id === exampleId) ?? FLOW_EXAMPLES[0];
  const steps = mode === "layman" ? example.layman : example.code;
  const activeStep = steps[stepIndex] ?? steps[0];
  const progress = Math.round(((stepIndex + 1) / steps.length) * 100);

  const goNext = useCallback(() => {
    setStepIndex((i) => {
      if (i >= steps.length - 1) {
        setCelebrate(true);
        setTouring(false);
        return i;
      }
      return i + 1;
    });
  }, [steps.length]);

  useEffect(() => {
    if (!touring) return undefined;
    const id = window.setInterval(goNext, 2800);
    return () => window.clearInterval(id);
  }, [touring, goNext]);

  useEffect(() => {
    setCelebrate(false);
  }, [exampleId, mode]);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "ArrowRight") goNext();
      if (e.key === "ArrowLeft") setStepIndex((i) => Math.max(0, i - 1));
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [goNext]);

  function resetJourney() {
    setStepIndex(0);
    setTouring(false);
    setCelebrate(false);
  }

  function selectExample(id: FlowExampleId) {
    setExampleId(id);
    resetJourney();
  }

  function selectMode(next: FlowMode) {
    setMode(next);
    resetJourney();
  }

  return (
    <div className="mx-auto max-w-5xl animate-fade-up pb-8">
      <div className="overflow-hidden rounded-3xl border border-slate-200/80 bg-gradient-to-b from-white via-white to-sky-50/40 shadow-xl shadow-sky-500/10 dark:border-slate-700 dark:from-slate-950 dark:via-slate-950 dark:to-indigo-950/30">
        <div className="border-b border-slate-200/60 bg-slate-900 px-4 py-3 text-center dark:border-slate-800">
          <p className="text-xs font-medium text-slate-300">
            {celebrate
              ? "🎉 Full path traced — you could ship this without a debugger!"
              : touring
                ? "▶ Guided tour rolling…"
                : "Learn by hopping through each hand-off"}
          </p>
          <div className="mx-auto mt-2 h-1.5 max-w-md overflow-hidden rounded-full bg-slate-700">
            <div
              className="h-full rounded-full bg-gradient-to-r from-sky-400 to-violet-500 transition-all duration-500"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        <div className="p-6 sm:p-8">
          <div className="flex flex-col items-center text-center">
            <BrainHero lit={touring || celebrate} />
            <p className="section-label mt-4">Chaser flow lab</p>
            <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white sm:text-3xl">
              Follow one message end to end
            </h1>
            <div className="mt-5 inline-flex rounded-xl border border-slate-200/80 bg-white/90 p-1 dark:border-slate-600 dark:bg-slate-900/90">
              {(
                [
                  ["layman", "🙂 Normal flow"],
                  ["code", "🛠 Code flow"],
                ] as const
              ).map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => selectMode(value)}
                  className={`rounded-lg px-3 py-2 text-xs font-semibold transition sm:px-4 sm:text-sm ${
                    mode === value
                      ? "bg-gradient-to-br from-sky-500 to-indigo-600 text-white shadow"
                      : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-8 grid gap-3 sm:grid-cols-3">
            {FLOW_EXAMPLES.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => selectExample(item.id)}
                className={`rounded-2xl border p-4 text-left transition ${
                  item.id === exampleId
                    ? "border-sky-400 bg-sky-50/80 ring-2 ring-sky-500/30 dark:border-sky-600 dark:bg-sky-950/40"
                    : "border-slate-200/80 bg-white hover:border-sky-200 dark:border-slate-700 dark:bg-slate-900/50"
                }`}
              >
                <p className="text-[10px] font-bold uppercase tracking-wider text-violet-600 dark:text-violet-400">
                  {item.tagline}
                </p>
                <p className="mt-1 font-semibold text-slate-900 dark:text-white">{item.title}</p>
                <p className="mt-2 font-mono text-xs text-slate-600 dark:text-slate-300">
                  &ldquo;{item.userMessage}&rdquo;
                </p>
              </button>
            ))}
          </div>

          {mode === "code" ? (
            <div className="mt-8 rounded-2xl border border-dashed border-indigo-200/80 bg-indigo-50/50 p-4 dark:border-indigo-800 dark:bg-indigo-950/30">
              <p className="text-xs font-bold uppercase tracking-wide text-indigo-700 dark:text-indigo-300">
                Your call stack so far
              </p>
              <div className="mt-2 flex flex-wrap items-center gap-1 font-mono text-[11px] sm:text-xs">
                {steps.slice(0, stepIndex + 1).map((step, i) => (
                  <span key={`trace-${i}-${step.title}`} className="inline-flex items-center gap-1">
                    {i > 0 ? (
                      <span className="text-indigo-400" aria-hidden>
                        →
                      </span>
                    ) : null}
                    <span
                      className={`rounded-md px-1.5 py-0.5 ${
                        i === stepIndex
                          ? "bg-indigo-600 text-white"
                          : "bg-white text-indigo-900 dark:bg-slate-900 dark:text-indigo-200"
                      }`}
                    >
                      {step.method ?? step.title}
                    </span>
                  </span>
                ))}
              </div>
              <p className="mt-2 text-[11px] text-indigo-800/80 dark:text-indigo-200/80">
                Tip: use ← → arrow keys like stepping through a debugger — without opening one.
              </p>
            </div>
          ) : null}

          <p className="mt-8 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            Journey map — tap a stop
          </p>
          <div className="app-scrollbar mt-3 flex items-start gap-0 overflow-x-auto pb-2">
            {steps.map((step, index) => (
              <div key={`${step.title}-${index}`} className="flex items-start">
                <button
                  type="button"
                  onClick={() => setStepIndex(index)}
                  className="flex w-[4.75rem] shrink-0 flex-col items-center gap-1 sm:w-20"
                >
                  <div
                    className={`flex h-11 w-11 items-center justify-center rounded-2xl border-2 text-lg transition-all sm:h-12 sm:w-12 ${
                      index === stepIndex
                        ? `scale-110 border-white bg-gradient-to-br ${LAYER_COLORS[step.layer]} text-white shadow-lg`
                        : index < stepIndex
                          ? "border-emerald-400 bg-emerald-50 dark:border-emerald-600 dark:bg-emerald-950/50"
                          : "border-slate-200 bg-white dark:border-slate-600 dark:bg-slate-900"
                    }`}
                  >
                    {index < stepIndex ? "✓" : step.emoji}
                  </div>
                  <span className="text-center text-[9px] font-semibold leading-tight text-slate-500">
                    {index + 1}
                  </span>
                </button>
                {index < steps.length - 1 ? (
                  <div
                    className={`mt-5 h-0.5 w-3 shrink-0 sm:w-5 ${
                      index < stepIndex ? "bg-sky-500" : "bg-slate-200 dark:bg-slate-700"
                    }`}
                  />
                ) : null}
              </div>
            ))}
          </div>

          <div
            key={`${exampleId}-${mode}-${stepIndex}`}
            className="mt-8 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-inner animate-fade-up dark:border-slate-700 dark:bg-slate-900/80 sm:p-6"
          >
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`rounded-full bg-gradient-to-r px-3 py-1 text-[10px] font-bold uppercase tracking-wide text-white ${LAYER_COLORS[activeStep.layer]}`}
              >
                {layerLabel(activeStep.layer)}
              </span>
              <span className="text-xs text-slate-500 dark:text-slate-400">
                Step {stepIndex + 1} / {steps.length}
              </span>
            </div>
            <h2 className="mt-3 flex items-center gap-2 text-xl font-bold text-slate-900 dark:text-white">
              <span>{activeStep.emoji}</span>
              {activeStep.title}
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
              {activeStep.body}
            </p>
            {mode === "code" && (activeStep.method || activeStep.file || activeStep.handsOff || activeStep.code) ? (
              <div className="mt-5 space-y-3 rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-950/60">
                {activeStep.method ? (
                  <p className="font-mono text-sm font-semibold text-indigo-700 dark:text-indigo-300">
                    {activeStep.method}
                  </p>
                ) : null}
                {activeStep.file ? (
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    <span className="font-semibold text-slate-700 dark:text-slate-300">File </span>
                    {activeStep.file}
                  </p>
                ) : null}
                {activeStep.handsOff ? (
                  <p className="text-sm text-slate-700 dark:text-slate-200">
                    <span className="font-semibold">Hands off → </span>
                    {activeStep.handsOff}
                  </p>
                ) : null}
                {activeStep.code ? (
                  <pre className="app-scrollbar overflow-x-auto rounded-lg bg-slate-900 p-3 text-left text-xs leading-relaxed text-sky-100">
                    {activeStep.code}
                  </pre>
                ) : null}
              </div>
            ) : null}

            <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-5 dark:border-slate-800">
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  disabled={stepIndex === 0}
                  onClick={() => setStepIndex((i) => Math.max(0, i - 1))}
                  className="rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 transition enabled:hover:bg-slate-50 disabled:opacity-40 dark:border-slate-600 dark:text-slate-200 dark:enabled:hover:bg-slate-800"
                >
                  ← Previous
                </button>
                <button
                  type="button"
                  disabled={stepIndex >= steps.length - 1}
                  onClick={goNext}
                  className="rounded-lg bg-gradient-to-r from-sky-500 to-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow transition enabled:hover:opacity-95 disabled:opacity-40"
                >
                  Next →
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setTouring((t) => !t);
                    if (touring) setCelebrate(false);
                  }}
                  className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
                    touring
                      ? "bg-amber-100 text-amber-900 dark:bg-amber-900/40 dark:text-amber-100"
                      : "border border-slate-200 text-slate-700 dark:border-slate-600 dark:text-slate-200"
                  }`}
                >
                  {touring ? "⏸ Pause tour" : "▶ Auto tour"}
                </button>
                <button
                  type="button"
                  onClick={resetJourney}
                  className="rounded-lg px-3 py-2 text-sm text-slate-500 hover:text-slate-800 dark:hover:text-slate-200"
                >
                  Reset
                </button>
              </div>
            </div>
          </div>

          <p className="mt-6 text-center text-sm text-slate-600 dark:text-slate-400">
            <span className="font-semibold text-slate-800 dark:text-slate-200">Outcome: </span>
            {example.outcome}
          </p>

          <ChaserFlowsDocChat />
        </div>
      </div>
    </div>
  );
}