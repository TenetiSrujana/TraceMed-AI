import { Empty, NextStep, Pill, StepHeader } from "../ui";

export default function ChangesStep({ documents, current, oldId, setOldId, report, onCompare, onNext, busy }) {
  const others = documents.filter((d) => d.id !== current.id);

  return (
    <>
      <StepHeader
        number={4}
        title="Compare versions"
        what="When a new version of the document arrives, compare it with the old one. TraceMed shows every changed word and marks affected tests as outdated."
        why="Without this, teams re-read the whole PDF and often retest everything. Here only changed rules need new tests; valid tests carry over."
      />

      {others.length === 0 ? (
        <Empty>
          Upload a second version of this document in Step 1 (or load the sample, which has two
          versions) to compare them.
        </Empty>
      ) : (
        <div className="toolbar">
          <div className="compare-pick">
            <span>
              Compare <b>{current.version}</b> (current) with
            </span>
            <select value={oldId} onChange={(e) => setOldId(e.target.value)}>
              <option value="">choose the older version</option>
              {others.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.version} · {d.title}
                </option>
              ))}
            </select>
          </div>
          <button disabled={!oldId || !!busy} onClick={onCompare}>
            Compare
          </button>
        </div>
      )}

      {report && (
        <>
          <div className="result-grid">
            <div className="result green"><b>{report.added.length}</b><span>new rules</span></div>
            <div className="result amber"><b>{report.modified.length}</b><span>changed rules</span></div>
            <div className="result red"><b>{report.deleted.length}</b><span>removed rules</span></div>
            <div className="result"><b>{report.unchanged_count}</b><span>unchanged</span></div>
          </div>

          <p className="takeaway">
            <b>What to do:</b> write new tests for only{" "}
            <b>{report.sections_needing_testcases.length}</b> rule(s).{" "}
            {report.testcases_marked_stale} existing test(s) were marked outdated
            {report.testcases_carried_over > 0 &&
              ` and ${report.testcases_carried_over} were carried over to this version`}
            . Go to Step 3 and filter by &ldquo;Outdated&rdquo;.
          </p>

          <div className="legend">
            <span className="delete">removed text</span>
            <span className="insert">added text</span>
          </div>

          <div className="cards">
            {report.changes.map((c) => (
              <article key={c.title} className="card">
                <div className="card-head">
                  <h4>{c.title}</h4>
                  <Pill tone="amber">changed · page {c.page}</Pill>
                </div>
                <p className="diff">
                  {c.diff.map((part, i) => (
                    <span key={i} className={part.type}>
                      {part.text}{" "}
                    </span>
                  ))}
                </p>
              </article>
            ))}
            {report.added.map((t) => (
              <article key={t} className="card">
                <div className="card-head">
                  <h4>{t}</h4>
                  <Pill tone="green">new rule</Pill>
                </div>
              </article>
            ))}
            {report.deleted.map((t) => (
              <article key={t} className="card">
                <div className="card-head">
                  <h4>{t}</h4>
                  <Pill tone="red">removed</Pill>
                </div>
              </article>
            ))}
          </div>
        </>
      )}

      <NextStep label="Export audit sheet" onClick={onNext} />
    </>
  );
}
