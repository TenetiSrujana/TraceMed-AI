import { useMemo, useState } from "react";
import { Empty, Highlight, NextStep, Pill, RiskPill, StepHeader, TestCase } from "../ui";

const FILTERS = [
  ["all", "All"],
  ["high", "High risk"],
  ["untested", "No test yet"],
  ["outdated", "Outdated"],
  ["vague", "Vague"],
];

const RISK_ORDER = { High: 0, Medium: 1, Low: 2 };

export default function TestsStep({ sections, matrix, onGenerateOne, onGenerateBatch, onNext, busy, batch }) {
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [riskFirst, setRiskFirst] = useState(true);
  const [selected, setSelected] = useState(null);

  const requirements = sections.filter((s) => s.content.trim());

  const hasValid = (s) => s.testcases.some((t) => !t.stale);
  const isOutdated = (s) => s.testcases.length > 0 && !hasValid(s);

  // Apply filter, search and sorting
  const visible = useMemo(() => {
    let list = requirements.filter((s) => {
      if (filter === "high") return s.risk.level === "High";
      if (filter === "untested") return !s.testcases.length;
      if (filter === "outdated") return isOutdated(s);
      if (filter === "vague") return s.vague_terms.length;
      return true;
    });
    if (search) {
      const q = search.toLowerCase();
      list = list.filter((s) => (s.title + s.content).toLowerCase().includes(q));
    }
    if (riskFirst) {
      list = [...list].sort((a, b) => RISK_ORDER[a.risk.level] - RISK_ORDER[b.risk.level]);
    }
    return list;
  }, [requirements, filter, search, riskFirst]);

  const current = requirements.find((s) => s.id === selected) || visible[0];
  const missing = requirements.filter((s) => !hasValid(s)).length;

  return (
    <>
      <StepHeader
        number={3}
        title="Write test cases"
        what="Pick a requirement and let AI draft a step-by-step test case. Safety-critical (high-risk) rules are listed first."
        why="Every requirement needs a test before the device can be approved. AI drafts in seconds; the engineer reviews."
      />

      <div className="toolbar">
        <div className="score">
          <b>{matrix?.coverage_percent ?? 0}%</b>
          <span>
            of requirements have a test · high risk: {matrix?.high_risk_covered ?? 0} of{" "}
            {matrix?.high_risk_total ?? 0}
          </span>
        </div>
        {missing > 0 && (
          <button disabled={!!busy} onClick={onGenerateBatch}>
            Write tests for next {Math.min(batch, missing)} (high risk first)
          </button>
        )}
      </div>

      <div className="filters">
        <input
          type="search"
          placeholder="Search requirements..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <div className="chips">
          {FILTERS.map(([key, label]) => (
            <button
              key={key}
              className={filter === key ? "chip active" : "chip"}
              onClick={() => setFilter(key)}
            >
              {label}
            </button>
          ))}
        </div>
        <label className="toggle">
          <input type="checkbox" checked={riskFirst} onChange={(e) => setRiskFirst(e.target.checked)} />
          High risk first
        </label>
      </div>

      <div className="split">
        <ul className="req-list">
          {visible.length === 0 && <li className="muted">No requirements match.</li>}
          {visible.map((s) => (
            <li
              key={s.id}
              className={s.id === current?.id ? "active" : ""}
              onClick={() => setSelected(s.id)}
            >
              <span className="req-title">{s.title}</span>
              <span className="req-badges">
                <span className={`dot ${s.risk.level.toLowerCase()}`} title={`${s.risk.level} risk`} />
                {isOutdated(s) ? (
                  <Pill tone="red">outdated</Pill>
                ) : hasValid(s) ? (
                  <Pill tone="green">tested</Pill>
                ) : (
                  <Pill>no test</Pill>
                )}
              </span>
            </li>
          ))}
        </ul>

        <div className="detail">
          {!current ? (
            <Empty>Select a requirement on the left.</Empty>
          ) : (
            <>
              <div className="card-head">
                <h3>{current.title}</h3>
                <span className="muted small">Page {current.page}</span>
              </div>
              <div className="chips">
                <RiskPill risk={current.risk} />
                <span className="muted small">{current.risk.reason}</span>
              </div>

              <p className="req-text">
                <Highlight text={current.content} terms={current.vague_terms} />
              </p>

              {current.review?.suggested_rewrite && (
                <p className="rewrite">
                  <b>Clearer version (from Step 2):</b> {current.review.suggested_rewrite}
                </p>
              )}

              <div className="card-head">
                <h4>Test case</h4>
                {!hasValid(current) && (
                  <button disabled={!!busy} onClick={() => onGenerateOne(current.id)}>
                    {current.testcases.length ? "Write updated test case" : "Write test case with AI"}
                  </button>
                )}
              </div>

              {current.testcases.length === 0 && (
                <Empty>No test case yet. Click the button above; it takes about 30 seconds.</Empty>
              )}
              {[...current.testcases].reverse().map((tc) => (
                <TestCase key={tc.id} text={tc.text} stale={tc.stale} />
              ))}
            </>
          )}
        </div>
      </div>

      <NextStep label="Compare versions" onClick={onNext} />
    </>
  );
}
