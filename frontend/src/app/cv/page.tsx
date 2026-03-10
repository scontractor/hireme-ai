"use client";

import { useState, useEffect } from "react";
import { cvApi, type MasterCV } from "@/lib/api";
import { Save, RefreshCw, ExternalLink, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { formatDistanceToNow } from "date-fns";

export default function CVPage() {
  const [cv, setCV] = useState<MasterCV | null>(null);
  const [latex, setLatex] = useState("");
  const [candidateName, setCandidateName] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [recompiling, setRecompiling] = useState(false);

  useEffect(() => {
    cvApi.getMaster()
      .then((data) => {
        setCV(data);
        setLatex(data.latex_source);
        setCandidateName(data.candidate_name ?? "");
      })
      .catch(() => {
        // No CV yet — start with a template
        setLatex(LATEX_TEMPLATE);
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    if (!latex.trim()) return toast.error("LaTeX cannot be empty.");
    setSaving(true);
    try {
      const updated = await cvApi.upsertMaster(latex, candidateName || undefined);
      setCV(updated);
      toast.success("Master CV saved and compiled.");
    } catch (e: any) {
      toast.error(e.message ?? "Failed to save CV.");
    } finally {
      setSaving(false);
    }
  };

  const handleRecompile = async () => {
    setRecompiling(true);
    try {
      const { pdf_url } = await cvApi.recompile();
      setCV((prev) => prev ? { ...prev, pdf_url } : prev);
      toast.success("PDF recompiled.");
    } catch (e: any) {
      toast.error(e.message ?? "Recompile failed.");
    } finally {
      setRecompiling(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
        <Loader2 className="animate-spin text-zinc-500" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex flex-col">
      <header className="border-b border-zinc-800 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-lg font-semibold">Master CV</span>
          {cv && (
            <span className="text-xs text-zinc-500">
              Last updated {formatDistanceToNow(new Date(cv.updated_at))} ago
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {cv?.pdf_url && (
            <>
              <button
                onClick={handleRecompile}
                disabled={recompiling}
                className="flex items-center gap-1.5 text-sm text-zinc-400 hover:text-zinc-200 border border-zinc-700 px-3 py-1.5 rounded-lg transition-colors disabled:opacity-50"
              >
                <RefreshCw size={13} className={recompiling ? "animate-spin" : ""} />
                Recompile
              </button>
              <a
                href={cv.pdf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-1.5 text-sm text-zinc-400 hover:text-zinc-200 border border-zinc-700 px-3 py-1.5 rounded-lg transition-colors"
              >
                <ExternalLink size={13} /> View PDF
              </a>
            </>
          )}
          <button
            onClick={handleSave}
            disabled={saving}
            className="flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-sm px-4 py-1.5 rounded-lg transition-colors"
          >
            {saving ? <Loader2 size={13} className="animate-spin" /> : <Save size={13} />}
            Save & compile
          </button>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Editor */}
        <div className="flex-1 flex flex-col">
          <div className="px-6 py-3 border-b border-zinc-800 flex items-center gap-4">
            <label className="text-xs text-zinc-500">Candidate name</label>
            <input
              value={candidateName}
              onChange={(e) => setCandidateName(e.target.value)}
              placeholder="Your full name"
              className="bg-transparent border-b border-zinc-700 text-sm focus:outline-none focus:border-zinc-400 pb-0.5 w-60"
            />
          </div>
          <textarea
            value={latex}
            onChange={(e) => setLatex(e.target.value)}
            className="flex-1 bg-zinc-900 text-zinc-200 font-mono text-xs p-6 focus:outline-none resize-none"
            spellCheck={false}
          />
        </div>

        {/* PDF Preview */}
        {cv?.pdf_url && (
          <div className="w-[500px] shrink-0 border-l border-zinc-800">
            <div className="px-4 py-3 border-b border-zinc-800 text-xs text-zinc-500 uppercase tracking-widest">
              PDF Preview
            </div>
            <iframe
              src={cv.pdf_url}
              className="w-full h-full"
              title="CV Preview"
            />
          </div>
        )}
      </div>
    </div>
  );
}

const LATEX_TEMPLATE = `\\documentclass[11pt,a4paper]{article}
\\usepackage[margin=1in]{geometry}
\\usepackage{enumitem}
\\usepackage{hyperref}
\\usepackage{parskip}

\\begin{document}

% ── Header ──────────────────────────────────────────────────
\\begin{center}
  {\\LARGE \\textbf{Your Name}} \\\\[4pt]
  London, UK \\quad|\\quad your.email@example.com \\quad|\\quad linkedin.com/in/yourprofile
\\end{center}

\\hrule
\\vspace{8pt}

% ── Summary ─────────────────────────────────────────────────
\\section*{Professional Summary}
Replace this with your professional summary. Keep it to 3--4 sentences.

% ── Experience ──────────────────────────────────────────────
\\section*{Experience}

\\textbf{Senior Product Manager} \\hfill \\textit{Jan 2022 -- Present} \\\\
Company Name, London

\\begin{itemize}[leftmargin=*,nosep]
  \\item Describe your most impactful achievement with a metric (e.g. grew DAU by 40\\%).
  \\item Second bullet point with another quantified outcome.
  \\item Third bullet with a relevant keyword from your domain.
\\end{itemize}

\\vspace{6pt}

\\textbf{Product Manager} \\hfill \\textit{Jun 2019 -- Dec 2021} \\\\
Previous Company, Munich

\\begin{itemize}[leftmargin=*,nosep]
  \\item Achievement with result.
  \\item Achievement with result.
\\end{itemize}

% ── Education ───────────────────────────────────────────────
\\section*{Education}

\\textbf{MSc Your Degree} \\hfill \\textit{2017 -- 2019} \\\\
Your University, City

% ── Skills ──────────────────────────────────────────────────
\\section*{Skills}

\\textbf{Product:} Roadmapping, OKRs, A/B testing, user research, Agile/Scrum \\\\
\\textbf{Technical:} SQL, Python, REST APIs, RAG pipelines, GenAI \\\\
\\textbf{Tools:} Jira, Confluence, Figma, Mixpanel, Amplitude

\\end{document}
`;
