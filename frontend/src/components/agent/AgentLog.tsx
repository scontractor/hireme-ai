"use client";

import { useEffect, useRef } from "react";
import type { AgentEvent } from "@/lib/api";
import { Cpu, Search, FileCode, CheckCircle, AlertTriangle, Loader2 } from "lucide-react";

interface Props {
  events: AgentEvent[];
  running: boolean;
}

const EVENT_ICONS: Record<string, React.ReactNode> = {
  step:        <Cpu size={13} className="text-blue-400 shrink-0 mt-0.5" />,
  tool_call:   <Search size={13} className="text-amber-400 shrink-0 mt-0.5" />,
  tool_result: <FileCode size={13} className="text-zinc-500 shrink-0 mt-0.5" />,
  output:      <CheckCircle size={13} className="text-emerald-400 shrink-0 mt-0.5" />,
  error:       <AlertTriangle size={13} className="text-red-400 shrink-0 mt-0.5" />,
};

const EVENT_LABEL: Record<string, string> = {
  step:        "Step",
  tool_call:   "Tool call",
  tool_result: "Result",
  output:      "Output ready",
  error:       "Error",
};

export default function AgentLog({ events, running }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events]);

  if (!events.length && !running) {
    return (
      <div className="flex-1 flex items-center justify-center text-zinc-600 text-sm">
        Agent log will appear here once you submit a job.
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto p-4 font-mono text-xs space-y-2">
      {events.map((evt, i) => (
        <div key={i} className="flex gap-2">
          {EVENT_ICONS[evt.event] ?? <Cpu size={13} className="shrink-0 mt-0.5" />}
          <div className="flex flex-col gap-0.5">
            <span className="text-zinc-500 uppercase text-[10px] tracking-wider">
              {EVENT_LABEL[evt.event] ?? evt.event}
            </span>
            <span
              className={
                evt.event === "error"
                  ? "text-red-300"
                  : evt.event === "output"
                  ? "text-emerald-300"
                  : "text-zinc-300"
              }
            >
              {typeof evt.data === "string"
                ? evt.data
                : JSON.stringify(evt.data).slice(0, 300)}
            </span>
          </div>
        </div>
      ))}

      {running && (
        <div className="flex gap-2 items-center text-zinc-500">
          <Loader2 size={13} className="animate-spin shrink-0" />
          <span>Thinking…</span>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
