// Small reusable pieces used across the app.
import { ArrowIcon } from "./icons";

export function Pill({ tone = "neutral", children, title }) {
  return (
    <span className={`pill ${tone}`} title={title}>
      {children}
    </span>
  );
}

export const RISK_TONE = { High: "red", Medium: "amber", Low: "neutral" };

export function RiskPill({ risk }) {
  if (!risk) return null;
  const level = typeof risk === "string" ? risk : risk.level;
  const reason = typeof risk === "string" ? "" : risk.reason;
  return (
    <Pill tone={RISK_TONE[level]} title={reason}>
      {level} risk
    </Pill>
  );
}

export function Stat({ label, value, hint, tone = "", progress }) {
  return (
    <div className={`stat ${tone}`}>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {progress !== undefined && (
        <div className="bar">
          <div style={{ width: `${progress}%` }} />
        </div>
      )}
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  );
}

// Top of every workspace step: what it does and why it matters
export function StepHeader({ number, title, what, why }) {
  return (
    <div className="step-header">
      <span className="step-number">Step {number}</span>
      <h2>{title}</h2>
      <p className="step-what">{what}</p>
      <div className="why">
        <b>Why this matters:</b> {why}
      </div>
    </div>
  );
}

// Bottom of every step: one clear button to the next step
export function NextStep({ label, onClick }) {
  return (
    <div className="next-step">
      <button className="ghost" onClick={onClick}>
        Next: {label} <ArrowIcon size={16} />
      </button>
    </div>
  );
}

// Wraps each vague word in a yellow highlight
export function Highlight({ text, terms }) {
  const clean = (text || "").normalize("NFKC");
  if (!terms?.length) return clean;

  const escaped = terms.map((t) => t.term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const pattern = new RegExp(`\\b(${escaped.join("|")})\\b`, "gi");

  return clean.split(pattern).map((part, i) =>
    i % 2 === 1 ? <mark key={i}>{part}</mark> : part
  );
}

// Shows Gemini's Markdown test case as clean headings and lines
export function TestCase({ text, stale }) {
  // Skip any chatty intro before the first heading, and "---" lines
  const raw = (text || "").replace(/\*\*/g, "");
  const start = raw.indexOf("#");
  const lines = (start > 0 ? raw.slice(start) : raw)
    .split("\n")
    .filter((line) => !/^\s*-{3,}\s*$/.test(line));

  return (
    <div className={stale ? "testcase stale" : "testcase"}>
      {stale && <Pill tone="red">Outdated: the requirement changed</Pill>}
      {lines.map((line, i) =>
        line.startsWith("#") ? (
          <h5 key={i}>{line.replace(/^#+\s*/, "")}</h5>
        ) : line.trim() ? (
          <p key={i}>{line}</p>
        ) : null
      )}
    </div>
  );
}

export function Empty({ children }) {
  return <div className="empty">{children}</div>;
}
