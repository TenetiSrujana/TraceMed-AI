import {
  AlertIcon, ArrowIcon, ClockIcon, CompareIcon, DownloadIcon, FileIcon,
  RefreshIcon, SearchCheckIcon, ShieldIcon, SparkIcon, UploadIcon, UsersIcon,
} from "../components/icons";

const PROBLEMS = [
  {
    icon: AlertIcon,
    title: "Vague rules",
    text: "“Batteries last approximately 300 cycles under typical use.” When is that a pass? Testers find unclear rules late, after time is already spent.",
  },
  {
    icon: ClockIcon,
    title: "Test cases written by hand",
    text: "QA engineers write step-by-step tests for every rule. Real requirement documents run to hundreds of pages.",
  },
  {
    icon: RefreshIcon,
    title: "Every new version restarts the work",
    text: "When version 2 arrives, teams compare PDFs by eye to find what changed and which tests are now wrong.",
  },
  {
    icon: FileIcon,
    title: "Audit paperwork",
    text: "Regulators expect a table linking every requirement to its test. Teams usually build it by hand in Excel.",
  },
];

const STEPS = [
  { icon: UploadIcon, title: "Upload", text: "Upload the requirements PDF. TraceMed splits it into individual rules." },
  { icon: SearchCheckIcon, title: "Check quality", text: "Flags vague words and gives a testable rewrite before any testing starts." },
  { icon: SparkIcon, title: "Write tests", text: "AI drafts step-by-step test cases, safety-critical rules first." },
  { icon: CompareIcon, title: "Compare versions", text: "New version? See word-level changes and exactly which tests are outdated." },
  { icon: DownloadIcon, title: "Export", text: "Download the requirement-to-test traceability sheet for audits." },
];

const BEFORE_AFTER = [
  ["Find unclear rules", "Read every page and hope to notice", "Flagged instantly, with an AI rewrite"],
  ["Write test cases", "By hand, one rule at a time", "AI draft in about 30 seconds per rule, engineer reviews"],
  ["Decide what to test first", "Experience and guesswork", "Risk priority: alarms and pressure limits first"],
  ["Handle a new version", "Compare two PDFs by eye", "Word-level diff; valid tests carried over, changed ones marked outdated"],
  ["Prepare for an audit", "Build a table in Excel", "One-click CSV export"],
];

export default function Home({ onTryDemo, onOpenWorkspace, hasDocuments, busy }) {
  return (
    <div className="home">
      {/* ---------- Hero ---------- */}
      <section className="hero">
        <div className="hero-text">
          <span className="eyebrow">AI for medical device quality teams</span>
          <h1>
            Test medical device requirements in <span className="accent">minutes</span>,
            not weeks.
          </h1>
          <p>
            TraceMed AI reads a device&apos;s requirement document, flags rules that
            cannot be tested, writes test cases with AI, and shows exactly what to
            retest when the document changes.
          </p>
          <div className="hero-actions">
            <button className="big" disabled={busy} onClick={onTryDemo}>
              Try it with a sample manual <ArrowIcon size={18} />
            </button>
            {hasDocuments && (
              <button className="big ghost" onClick={onOpenWorkspace}>
                Open my workspace
              </button>
            )}
          </div>
          <p className="small muted">
            The sample is a blood-pressure monitor manual in two versions. No sign-up needed.
          </p>
        </div>

        <div className="hero-card" aria-hidden="true">
          <div className="hc-row"><span className="hc-label">Requirement 2.1.1.1</span><span className="pill amber">vague</span></div>
          <p>Batteries provide <mark>approximately</mark> 300 cycles under <mark>typical</mark> use.</p>
          <div className="hc-arrow">AI rewrite</div>
          <p className="hc-good">The device <b>shall</b> complete <b>at least [300]</b> cycles under specified test conditions.</p>
          <div className="hc-row"><span className="pill green">testable</span><span className="pill amber">Medium risk</span></div>
        </div>
      </section>

      {/* ---------- Problem ---------- */}
      <section className="block" id="problem">
        <span className="eyebrow">The problem</span>
        <h2>Before a medical device is sold, every rule must be tested, and proven.</h2>
        <p className="lead">
          Think of a home blood-pressure monitor. Its manual has rules like
          &ldquo;inflate the cuff to 180 mmHg&rdquo; or &ldquo;vent within 2 seconds on
          overpressure&rdquo;. Each rule needs a written test, a result, and a record for
          regulators. Today most of that is manual.
        </p>
        <div className="grid-4">
          {PROBLEMS.map(({ icon: I, title, text }) => (
            <div key={title} className="feature">
              <div className="feature-icon red"><I /></div>
              <h3>{title}</h3>
              <p>{text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ---------- Why it matters ---------- */}
      <section className="block tinted">
        <span className="eyebrow">Why it matters</span>
        <h2>It is required by law, and it protects patients.</h2>
        <div className="grid-3">
          <div className="fact">
            <ShieldIcon />
            <h3>Regulation demands it</h3>
            <p>
              US FDA design controls (21 CFR 820.30) require design verification, and the
              medical software standard IEC 62304 expects requirements to be traced to tests.
            </p>
          </div>
          <div className="fact">
            <AlertIcon />
            <h3>Mistakes reach patients</h3>
            <p>
              A missed or outdated test on an alarm or pressure limit is not a small bug.
              It can affect someone&apos;s health.
            </p>
          </div>
          <div className="fact">
            <UsersIcon />
            <h3>Small teams feel it most</h3>
            <p>
              Large companies have big QA departments. Med-tech startups and small
              manufacturers do the same paperwork with a few people.
            </p>
          </div>
        </div>

        <h3 className="sub">Measured on the sample manual</h3>
        <div className="grid-4 numbers">
          <div><b>10 of 21</b><span>requirements flagged as vague before testing</span></div>
          <div><b>7</b><span>safety-critical (high-risk) rules put first in line</span></div>
          <div><b>4 of 27</b><span>sections really changed in version 2; the other 23 keep their tests</span></div>
          <div><b>1 click</b><span>to export the audit traceability sheet</span></div>
        </div>
      </section>

      {/* ---------- How it works ---------- */}
      <section className="block" id="how">
        <span className="eyebrow">How we solved it</span>
        <h2>Five steps, one screen.</h2>
        <div className="flow">
          {STEPS.map(({ icon: I, title, text }, i) => (
            <div key={title} className="flow-step">
              <div className="flow-icon"><I /></div>
              <span className="flow-num">{i + 1}</span>
              <h3>{title}</h3>
              <p>{text}</p>
            </div>
          ))}
        </div>

        <div className="table-wrap compare-table">
          <table>
            <thead>
              <tr><th>Task</th><th>Today (manual)</th><th>With TraceMed</th></tr>
            </thead>
            <tbody>
              {BEFORE_AFTER.map(([task, before, after]) => (
                <tr key={task}>
                  <td><b>{task}</b></td>
                  <td className="before">{before}</td>
                  <td className="after">{after}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* ---------- Responsible AI ---------- */}
      <section className="block tinted">
        <span className="eyebrow">Responsible AI</span>
        <h2>AI drafts. Engineers decide.</h2>
        <div className="grid-3">
          <div className="fact">
            <h3>No invented numbers</h3>
            <p>When a value is missing, the AI writes a placeholder like [X seconds] instead of guessing a safety limit.</p>
          </div>
          <div className="fact">
            <h3>Cheap checks first</h3>
            <p>Free rule-based checks run before any AI call, so AI is only used where it adds value.</p>
          </div>
          <div className="fact">
            <h3>Everything is reviewable</h3>
            <p>Every flag shows its reason, and every AI output can be read, checked and exported.</p>
          </div>
        </div>
      </section>

      {/* ---------- Call to action ---------- */}
      <section className="cta">
        <h2>See it work in under a minute.</h2>
        <button className="big light" disabled={busy} onClick={onTryDemo}>
          Try it with a sample manual <ArrowIcon size={18} />
        </button>
      </section>

      <footer className="footer">
        TraceMed AI · Built by Teneti Srujana ·{" "}
        <a href="https://github.com/TenetiSrujana/TraceMed-AI" target="_blank" rel="noreferrer">
          Source on GitHub
        </a>
      </footer>
    </div>
  );
}
