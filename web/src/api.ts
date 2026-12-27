export type Criterion = { id: string; question: string; weight: number; dealbreaker?: boolean };
export type Profile = { company: string; about: string; criteria: Criterion[] };
export type Request = { profile: Profile; opportunity: string };
export type Judgement = {
  criterion_id: string;
  answer: "yes" | "partial" | "no" | "unknown";
  reason: string;
  quote: string | null;
};
export type Decision = {
  verdict: "go" | "review" | "no-go";
  score: number;
  coverage: number;
  blockers: string[];
  open_questions: string[];
  judgements: Judgement[];
};

async function call<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : `Request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export const getSample = () => call<Request>("/api/sample");

export const decide = (request: Request) =>
  call<Decision>("/api/decisions", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(request),
  });
