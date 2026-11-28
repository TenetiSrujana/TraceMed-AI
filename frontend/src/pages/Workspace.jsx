import { CheckIcon, CompareIcon, DownloadIcon, SearchCheckIcon, SparkIcon, UploadIcon } from "../components/icons";
import { Stat } from "../components/ui";
import UploadStep from "../components/steps/UploadStep";
import QualityStep from "../components/steps/QualityStep";
import TestsStep from "../components/steps/TestsStep";
import ChangesStep from "../components/steps/ChangesStep";
import ExportStep from "../components/steps/ExportStep";

const STEPS = [
  { key: "upload", label: "Upload", icon: UploadIcon },
  { key: "quality", label: "Check quality", icon: SearchCheckIcon },
  { key: "tests", label: "Write tests", icon: SparkIcon },
  { key: "changes", label: "Compare versions", icon: CompareIcon },
  { key: "export", label: "Export audit sheet", icon: DownloadIcon },
];

export default function Workspace(props) {
  const { step, setStep, current, sections, matrix, report } = props;

  const requirements = sections.filter((s) => s.content.trim());
  const vague = requirements.filter((s) => s.vague_terms.length);
  const outdated = matrix ? matrix.rows.filter((r) => r.status === "Outdated").length : 0;

  // A tick in the sidebar when a step has been done
  const done = {
    upload: !!current,
    quality: vague.length > 0 && vague.every((s) => s.review),
    tests: matrix && matrix.total > 0 && matrix.covered === matrix.total,
    changes: !!report,
    export: false,
  };

  // Steps 2-5 need a document first
  const go = (key) => (current || key === "upload") && setStep(key);
  const next = (key) => () => go(key);

  return (
    <div className="workspace">
      <aside className="sidebar">
        {current && (
          <div className="current-doc">
            <span className="muted small">Working on</span>
            <b>{current.title}</b>
            <span className="pill">{current.version}</span>
          </div>
        )}
        <nav className="steps-nav">
          {STEPS.map(({ key, label, icon: I }, i) => (
            <button
              key={key}
              className={`step-link ${step === key ? "active" : ""} ${done[key] ? "done" : ""}`}
              disabled={!current && key !== "upload"}
              onClick={() => go(key)}
            >
              <span className="step-circle">{done[key] ? <CheckIcon size={14} /> : i + 1}</span>
              <I size={18} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>

      <div className="main">
        {current && step !== "upload" && (
          <section className="stats">
            <Stat label="Requirements" value={requirements.length} hint={`${sections.length} sections read`} />
            <Stat
              label="Vague"
              value={vague.length}
              tone={vague.length ? "amber" : "green"}
              hint="need clearer wording"
            />
            <Stat
              label="Test coverage"
              value={`${matrix?.coverage_percent ?? 0}%`}
              progress={matrix?.coverage_percent ?? 0}
              hint={`high risk ${matrix?.high_risk_covered ?? 0}/${matrix?.high_risk_total ?? 0}`}
            />
            <Stat label="Outdated tests" value={outdated} tone={outdated ? "red" : ""} hint="need rewriting" />
          </section>
        )}

        <section className="panel">
          {step === "upload" && (
            <UploadStep
              documents={props.documents}
              current={current}
              onSelect={props.onSelectDoc}
              onUpload={props.onUpload}
              onDemo={props.onDemo}
              onNext={next("quality")}
              busy={props.busy}
            />
          )}
          {step === "quality" && current && (
            <QualityStep
              sections={sections}
              onReview={props.onReview}
              onNext={next("tests")}
              busy={props.busy}
              batch={props.batch}
            />
          )}
          {step === "tests" && current && (
            <TestsStep
              sections={sections}
              matrix={matrix}
              onGenerateOne={props.onGenerateOne}
              onGenerateBatch={props.onGenerateBatch}
              onNext={next("changes")}
              busy={props.busy}
              batch={props.batch}
            />
          )}
          {step === "changes" && current && (
            <ChangesStep
              documents={props.documents}
              current={current}
              oldId={props.oldId}
              setOldId={props.setOldId}
              report={report}
              onCompare={props.onCompare}
              onNext={next("export")}
              busy={props.busy}
            />
          )}
          {step === "export" && current && <ExportStep documentId={current.id} matrix={matrix} />}
        </section>
      </div>
    </div>
  );
}
