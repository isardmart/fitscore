import type { Criterion, Decision } from "./api";

export function Result({ decision, criteria }: { decision: Decision; criteria: Criterion[] }) {
  const questions = new Map(criteria.map((c) => [c.id, c.question]));
  return (
    <section aria-live="polite">
      <header className={`verdict ${decision.verdict}`}>
        <strong>{decision.verdict.toUpperCase()}</strong>
        <span>
          score {decision.score}/100 · {Math.round(decision.coverage * 100)}% of criteria answered
        </span>
      </header>
      {decision.blockers.length > 0 && <p>Blocked by: {decision.blockers.join(" ")}</p>}
      {decision.open_questions.length > 0 && (
        <>
          <h3>Ask the client</h3>
          <ul>
            {decision.open_questions.map((q) => (
              <li key={q}>{q}</li>
            ))}
          </ul>
        </>
      )}
      <h3>Evidence</h3>
      {decision.judgements.map((j) => (
        <article key={j.criterion_id}>
          <span className={`tag ${j.answer}`}>{j.answer}</span> {questions.get(j.criterion_id)}
          <p>{j.reason}</p>
          {j.quote && <blockquote>{j.quote}</blockquote>}
        </article>
      ))}
    </section>
  );
}
