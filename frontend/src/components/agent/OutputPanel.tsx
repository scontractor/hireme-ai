"use client";

import { useState } from "react";
import { FileText, Code2, ExternalLink, Copy, CheckCheck } from "lucide-react";

type Tab = "cover_letter" | "cv_latex" | "pdf";

interface Output {
  cv_latex: string | null;
  pdf_url: string | null;
  cover_letter: string | null;
  summary: string;
}

interface Props {
  output: Output | null;
}

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <button
      onClick={copy}
      className="flex items-center gap-1 text-xs text-zinc-500 hover:text-zinc-300 transition-colors"
    >
      {copied ? <CheckCheck size={13} className="text-emerald-400" /> : <Copy size={13} />}
      {copied ? "Copied" : "Copy"}
    </button>
  );
}

export default function OutputPanel({ output }: Props) {
  const [tab, setTab] = useState<Tab>("cover_letter");

  if (!output) {
    return (
      <div className="flex-1 flex items-center justify-center text-zinc-600 text-sm">
        Tailored CV and cover letter will appear here.
      </div>
    );
  }

  const tabs: { id: Tab; label: string; icon: React.ReactNode; available: boolean }[] = [
    {
      id: "cover_letter",
      label: "Cover letter",
      icon: <FileText size={13} />,
      available: !!output.cover_letter,
    },
    {
      id: "cv_latex",
      label: "CV (LaTeX)",
      icon: <Code2 size={13} />,
      available: !!output.cv_latex,
    },
    {
      id: "pdf",
      label: "PDF",
      icon: <ExternalLink size={13} />,
      available: !!output.pdf_url,
    },
  ];

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Tabs */}
      <div className="flex border-b border-zinc-800">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => t.available && setTab(t.id)}
            disabled={!t.available}
            className={`flex items-center gap-1.5 px-4 py-2.5 text-xs font-medium transition-colors border-b-2 -mb-px ${
              tab === t.id
                ? "border-emerald-500 text-white"
                : "border-transparent text-zinc-500 hover:text-zinc-300 disabled:opacity-30 disabled:cursor-not-allowed"
            }`}
          >
            {t.icon}
            {t.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {tab === "cover_letter" && output.cover_letter && (
          <div className="space-y-3">
            <div className="flex justify-end">
              <CopyButton text={output.cover_letter} />
            </div>
            <pre className="whitespace-pre-wrap text-sm text-zinc-200 font-sans leading-relaxed">
              {output.cover_letter}
            </pre>
          </div>
        )}

        {tab === "cv_latex" && output.cv_latex && (
          <div className="space-y-3">
            <div className="flex justify-end">
              <CopyButton text={output.cv_latex} />
            </div>
            <pre className="whitespace-pre-wrap text-xs text-zinc-300 font-mono bg-zinc-900 rounded-lg p-4 overflow-x-auto">
              {output.cv_latex}
            </pre>
          </div>
        )}

        {tab === "pdf" && output.pdf_url && (
          <div className="space-y-4">
            <a
              href={output.pdf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 bg-emerald-700 hover:bg-emerald-600 text-white text-sm px-4 py-2 rounded-lg transition-colors"
            >
              <ExternalLink size={14} /> Open PDF
            </a>
            <iframe
              src={output.pdf_url}
              className="w-full rounded-lg border border-zinc-700"
              style={{ height: "70vh" }}
              title="Tailored CV PDF"
            />
          </div>
        )}
      </div>
    </div>
  );
}
