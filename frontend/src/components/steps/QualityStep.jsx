import { Empty, Highlight, NextStep, Pill, RiskPill, StepHeader } from "../ui";

export default function QualityStep({ sections, onReview, onNext, busy, batch }) {
  const requirements = sections.filter((s) => s.content.trim());
  const flagged = requirements.filter((s) => s.vague_terms.length);
  const waiting = flagged.filter((s) => !s.review).length;

  return (
    <>
      <StepHeader
        number={2}
        title="Check requirement quality"
        what="TraceMed looks for vague words like “approximately”, “typical” or “should”. AI then explains the problem and suggests a testable version."
        why="A tester must be able to say PASS or FAIL. Catching vague rules now saves wasted testing time later."
      />

      <div className="toolbar">
        <div className="score">
          <b>{flagged.length}</b>
          <span>of {requirements.length} requirements need clearer wording</span>
        </div>
        {waiting > 0 ? (
          <button disabled={!!busy} onClick={onReview}>
            Get AI rewrites for {Math.min(batch, waiting)} rules
          </button>
        ) : (
          flagged.length > 0 && <Pill tone="green">All flagged rules reviewed by AI</Pill>
        )}
      </div>

      {flagged.length === 0 && <Empty>All requirements are clear and testable.</Empty>}

      <div className="cards">
        {flagged.map((s) => (
          <article key={s.id} className="card">
            <div className="card-head">
              <h4>{s.title}</h4>
              <div>
                <RiskPill risk={s.risk} />
                {s.review &&
                  (s.review.testable ? (
                    <Pill tone="green">testable</Pill>
                  ) : (
                    <Pill tone="red">not testable</Pill>
                  ))}
              </div>
            </div>

            <p className="req-text">
              <Highlight text={s.content} terms={s.vague_terms} />
            </p>

            <div className="chips">
              {s.vague_terms.map((v) => (
                <Pill key={v.term} tone="amber">
                  “{v.term}” · {v.category}
                </Pill>
              ))}
            </div>

            {s.review ? (
              <>
                {s.review.problems.length > 0 && (
                  <ul className="problems">
                    {s.review.problems.map((p) => <li key={p}>{p}</li>)}
                  </ul>
                )}
                {s.review.suggested_rewrite && (
                  <p className="rewrite">
                    <b>Testable version:</b> {s.review.suggested_rewrite}
                  </p>
                )}
              </>
            ) : (
              <p className="muted small">AI rewrite not requested yet.</p>
            )}
          </article>
        ))}
      </div>

      <NextStep label="Write test cases" onClick={onNext} />
    </>
  );
}
