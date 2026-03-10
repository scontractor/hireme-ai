"use client";

import { useState, useRef } from "react";
import { applicationsApi, jobsApi, type AgentEvent } from "@/lib/api";
import AgentLog from "@/components/agent/AgentLog";
import OutputPanel from "@/components/agent/OutputPanel";
import { Loader2, Send, Link, FileText } from "lucide-react";
import { toast } from "sonner";

type InputMode = "url" | "text";

interface AgentOutput {
  cv_latex: string | null;
  pdf_url: string | null;
  cover_letter: string | null;
  summary: string;
}

export default function ApplyPage() {
  const [inputMode, setInputMode] = useState<InputMode>("url");
  const [url, setUrl] = useState("");
  const [rawText, setRawText] = useState("");
  const [instructions, setInstructions] = useState("");
  const [running, setRunning] = useState(false);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [output, setOutput] = useState<AgentOutput | null>(null);

  const abortRef = useRef(false);

  const handleSubmit = async () => {
    if (inputMode === "url" && !url.trim()) return toast.error("Enter a job URL.");
    if (inputMode === "text" && !rawText.trim()) return toast.error("Paste the job description.");

    setRunning(true);
    setEvents([]);
    setOutput(null);
    abortRef.current = false;

    await applicationsApi.generate(
      inputMode === "url" ? { url } : { raw_text: rawText },
      instructions || undefined,
      (event) => {
        setEvents((prev) => [...prev, event]);
        if (event.event === "output" && typeof event.data === "object") {
          setOutput(event.data as AgentOutput);
        }
      },
      () => setRunning(false),
      (err) => {
        toast.error(err);
        setRunning(false);
      }
    );
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex flex-col">
      {/* Header */}
      <header className="border-b border-zinc-800 px-6 py-4 flex items-center gap-3">
        <span className="text-lg font-semibold tracking-tight">ApplyAI</span>
        <span className="text-zinc-500 text-sm">Job Application Agent</span>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Left panel — Input */}
        <aside className="w-[420px] shrink-0 border-r border-zinc-800 flex flex-col">
          <div className="p-6 flex flex-col gap-4 flex-1 overflow-y-auto">
            <h2 className="font-medium text-sm text-zinc-400 uppercase tracking-widest">
              Job Input
            </h2>

            {/* Mode toggle */}
            <div className="flex rounded-lg overflow-hidden border border-zinc-700 text-sm">
              <button
                onClick={() => setInputMode("url")}
                className={`flex-1 flex items-center justify-center gap-2 py-2 transition-colors ${
                  inputMode === "url"
                    ? "bg-zinc-700 text-white"
                    : "text-zinc-400 hover:text-zinc-200"
                }`}
              >
                <Link size={14} /> URL
              </button>
              <button
                onClick={() => setInputMode("text")}
                className={`flex-1 flex items-center justify-center gap-2 py-2 transition-colors ${
                  inputMode === "text"
                    ? "bg-zinc-700 text-white"
                    : "text-zinc-400 hover:text-zinc-200"
                }`}
              >
                <FileText size={14} /> Paste text
              </button>
            </div>

            {inputMode === "url" ? (
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://jobs.example.com/product-manager-123"
                className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-3 py-2 text-sm placeholder:text-zinc-600 focus:outline-none focus:border-zinc-500"
              />
            ) : (
              <textarea
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
                placeholder="Paste the full job description here…"
                rows={12}
                className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-3 py-2 text-sm placeholder:text-zinc-600 focus:outline-none focus:border-zinc-500 resize-none font-mono"
              />
            )}

            {/* Optional instructions */}
            <div>
              <label className="text-xs text-zinc-500 mb-1 block">
                Additional instructions (optional)
              </label>
              <textarea
                value={instructions}
                onChange={(e) => setInstructions(e.target.value)}
                placeholder="e.g. Emphasise my GenAI experience. Use UK English."
                rows={3}
                className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-3 py-2 text-sm placeholder:text-zinc-600 focus:outline-none focus:border-zinc-500 resize-none"
              />
            </div>

            <button
              onClick={handleSubmit}
              disabled={running}
              className="mt-auto flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg px-4 py-2.5 text-sm font-medium transition-colors"
            >
              {running ? (
                <>
                  <Loader2 size={15} className="animate-spin" /> Agent running…
                </>
              ) : (
                <>
                  <Send size={15} /> Generate application
                </>
              )}
            </button>
          </div>
        </aside>

        {/* Middle panel — Agent log */}
        <div className="flex-1 flex flex-col overflow-hidden border-r border-zinc-800">
          <div className="px-6 py-3 border-b border-zinc-800">
            <h2 className="text-sm font-medium text-zinc-400 uppercase tracking-widest">
              Agent log
            </h2>
          </div>
          <AgentLog events={events} running={running} />
        </div>

        {/* Right panel — Output */}
        <div className="w-[480px] shrink-0 flex flex-col overflow-hidden">
          <div className="px-6 py-3 border-b border-zinc-800">
            <h2 className="text-sm font-medium text-zinc-400 uppercase tracking-widest">
              Output
            </h2>
          </div>
          <OutputPanel output={output} />
        </div>
      </div>
    </div>
  );
}
