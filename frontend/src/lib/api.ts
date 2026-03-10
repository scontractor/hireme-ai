const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// ── Types ─────────────────────────────────────────────────────────────────────

export interface MasterCV {
  id: string;
  latex_source: string;
  pdf_url: string | null;
  candidate_name: string | null;
  updated_at: string;
}

export interface Application {
  id: string;
  company: string;
  role_title: string;
  job_url: string | null;
  tailored_cv_latex: string | null;
  tailored_cv_pdf_url: string | null;
  cover_letter: string | null;
  ats_keywords_targeted: string | null;
  status: "draft" | "submitted" | "interview" | "rejected" | "offer";
  created_at: string;
  updated_at: string;
}

export interface AgentEvent {
  event: "step" | "tool_call" | "tool_result" | "output" | "error";
  data: string | Record<string, unknown>;
}

// ── Helpers ───────────────────────────────────────────────────────────────────

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail ?? "API error");
  }
  return res.json() as Promise<T>;
}

// ── CV API ────────────────────────────────────────────────────────────────────

export const cvApi = {
  getMaster: () => apiFetch<MasterCV>("/api/cv/master"),

  upsertMaster: (latex_source: string, candidate_name?: string) =>
    apiFetch<MasterCV>("/api/cv/master", {
      method: "PUT",
      body: JSON.stringify({ latex_source, candidate_name }),
    }),

  recompile: () =>
    apiFetch<{ pdf_url: string }>("/api/cv/master/compile", { method: "POST" }),
};

// ── Applications API ──────────────────────────────────────────────────────────

export const applicationsApi = {
  list: (skip = 0, limit = 50) =>
    apiFetch<Application[]>(`/api/applications?skip=${skip}&limit=${limit}`),

  get: (id: string) => apiFetch<Application>(`/api/applications/${id}`),

  updateStatus: (id: string, status: string, notes?: string) =>
    apiFetch<Application>(`/api/applications/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status, notes }),
    }),

  delete: (id: string) =>
    fetch(`${BASE_URL}/api/applications/${id}`, { method: "DELETE" }),

  /**
   * Stream agent events via SSE.
   * Calls onEvent for each parsed event, onDone when complete.
   */
  generate: async (
    jobInput: { url?: string; raw_text?: string },
    instructions: string | undefined,
    onEvent: (event: AgentEvent) => void,
    onDone: () => void,
    onError: (err: string) => void
  ) => {
    const res = await fetch(`${BASE_URL}/api/applications/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_input: jobInput, instructions }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: "Unknown error" }));
      onError(err.detail ?? "Failed to start agent");
      return;
    }

    const reader = res.body!.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const raw = line.slice(6).trim();
        if (raw === "[DONE]") {
          onDone();
          return;
        }
        try {
          const event: AgentEvent = JSON.parse(raw);
          onEvent(event);
        } catch {
          // skip malformed line
        }
      }
    }
    onDone();
  },
};

// ── Jobs API ──────────────────────────────────────────────────────────────────

export const jobsApi = {
  fetchDescription: (url: string) =>
    apiFetch<{ url: string; text: string }>("/api/jobs/fetch", {
      method: "POST",
      body: JSON.stringify({ url }),
    }),
};
