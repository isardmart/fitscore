import { useEffect, useState } from "react";
import { decide, getSample, type Decision, type Request } from "./api";
import { Result } from "./Result";

export function App() {
  const [request, setRequest] = useState<Request | null>(null);
  const [decision, setDecision] = useState<Decision | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getSample().then(setRequest, (e: Error) => setError(e.message));
  }, []);

  if (!request) return <main>{error || "Loading…"}</main>;

  async function assess() {
    setBusy(true);
    setError("");
    setDecision(null);
    try {
      setDecision(await decide(request!));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>fitscore</h1>
      <p>Should {request.profile.company} pursue this?</p>
      <label htmlFor="opportunity">Opportunity</label>
      <textarea
        id="opportunity"
        rows={9}
        value={request.opportunity}
        onChange={(e) => {
          setRequest({ ...request, opportunity: e.target.value });
          setDecision(null);
        }}
      />
      <button onClick={assess} disabled={busy}>
        {busy ? "Assessing…" : "Assess"}
      </button>
      {error && <p role="alert">{error}</p>}
      {decision && <Result decision={decision} criteria={request.profile.criteria} />}
    </main>
  );
}
