"use client";

import { useState, useEffect } from "react";
import { applicationsApi, type Application } from "@/lib/api";
import { formatDistanceToNow } from "date-fns";
import { ExternalLink, Trash2, ChevronRight, Loader2 } from "lucide-react";
import { toast } from "sonner";

const STATUS_STYLES: Record<string, string> = {
  draft:      "bg-zinc-700 text-zinc-300",
  submitted:  "bg-blue-900 text-blue-300",
  interview:  "bg-amber-900 text-amber-300",
  offer:      "bg-emerald-900 text-emerald-300",
  rejected:   "bg-red-900 text-red-300",
};

const STATUSES = ["draft", "submitted", "interview", "offer", "rejected"] as const;

export default function HistoryPage() {
  const [apps, setApps] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<Application | null>(null);

  useEffect(() => {
    applicationsApi.list()
      .then(setApps)
      .finally(() => setLoading(false));
  }, []);

  const handleStatusChange = async (id: string, status: string) => {
    try {
      const updated = await applicationsApi.updateStatus(id, status);
      setApps((prev) => prev.map((a) => (a.id === id ? updated : a)));
      if (selected?.id === id) setSelected(updated);
      toast.success("Status updated.");
    } catch {
      toast.error("Failed to update status.");
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this application?")) return;
    await applicationsApi.delete(id);
    setApps((prev) => prev.filter((a) => a.id !== id));
    if (selected?.id === id) setSelected(null);
    toast.success("Application deleted.");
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
      <header className="border-b border-zinc-800 px-6 py-4">
        <h1 className="text-lg font-semibold">Application History</h1>
        <p className="text-sm text-zinc-500">{apps.length} applications</p>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* List */}
        <div className="w-[360px] shrink-0 border-r border-zinc-800 overflow-y-auto">
          {apps.length === 0 && (
            <p className="p-6 text-sm text-zinc-500">No applications yet. Go apply to something!</p>
          )}
          {apps.map((app) => (
            <button
              key={app.id}
              onClick={() => setSelected(app)}
              className={`w-full text-left px-4 py-4 border-b border-zinc-800 hover:bg-zinc-900 transition-colors flex items-start justify-between gap-2 ${
                selected?.id === app.id ? "bg-zinc-900" : ""
              }`}
            >
              <div className="min-w-0">
                <div className="font-medium text-sm truncate">{app.company}</div>
                <div className="text-xs text-zinc-400 truncate">{app.role_title}</div>
                <div className="text-xs text-zinc-600 mt-1">
                  {formatDistanceToNow(new Date(app.created_at))} ago
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <span className={`text-[10px] px-2 py-0.5 rounded-full ${STATUS_STYLES[app.status]}`}>
                  {app.status}
                </span>
                <ChevronRight size={14} className="text-zinc-600" />
              </div>
            </button>
          ))}
        </div>

        {/* Detail */}
        {selected ? (
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="text-xl font-semibold">{selected.company}</h2>
                <p className="text-zinc-400">{selected.role_title}</p>
              </div>
              <div className="flex items-center gap-2">
                {selected.tailored_cv_pdf_url && (
                  <a
                    href={selected.tailored_cv_pdf_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1.5 text-sm border border-zinc-700 px-3 py-1.5 rounded-lg hover:bg-zinc-800 transition-colors"
                  >
                    <ExternalLink size={13} /> CV PDF
                  </a>
                )}
                <button
                  onClick={() => handleDelete(selected.id)}
                  className="text-red-500 hover:text-red-400 p-1.5 rounded-lg hover:bg-zinc-800 transition-colors"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>

            {/* Status */}
            <div>
              <label className="text-xs text-zinc-500 uppercase tracking-wider block mb-2">Status</label>
              <div className="flex flex-wrap gap-2">
                {STATUSES.map((s) => (
                  <button
                    key={s}
                    onClick={() => handleStatusChange(selected.id, s)}
                    className={`text-xs px-3 py-1.5 rounded-full border transition-colors ${
                      selected.status === s
                        ? STATUS_STYLES[s] + " border-transparent"
                        : "border-zinc-700 text-zinc-400 hover:bg-zinc-800"
                    }`}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            {/* ATS Keywords */}
            {selected.ats_keywords_targeted && (
              <div>
                <label className="text-xs text-zinc-500 uppercase tracking-wider block mb-2">ATS Keywords Targeted</label>
                <div className="flex flex-wrap gap-1.5">
                  {selected.ats_keywords_targeted.split(",").map((kw) => (
                    <span key={kw} className="text-xs bg-zinc-800 text-zinc-300 px-2 py-0.5 rounded">
                      {kw.trim()}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Cover Letter */}
            {selected.cover_letter && (
              <div>
                <label className="text-xs text-zinc-500 uppercase tracking-wider block mb-2">Cover Letter</label>
                <pre className="whitespace-pre-wrap text-sm text-zinc-200 font-sans leading-relaxed bg-zinc-900 rounded-lg p-4">
                  {selected.cover_letter}
                </pre>
              </div>
            )}
          </div>
        ) : (
          <div className="flex-1 flex items-center justify-center text-zinc-600 text-sm">
            Select an application to view details.
          </div>
        )}
      </div>
    </div>
  );
}
