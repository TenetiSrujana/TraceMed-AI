import { FileIcon, UploadIcon } from "../icons";
import { NextStep, StepHeader } from "../ui";

export default function UploadStep({ documents, current, onSelect, onUpload, onDemo, onNext, busy }) {
  return (
    <>
      <StepHeader
        number={1}
        title="Upload a requirements document"
        what="Upload the device's requirements PDF. TraceMed reads it and splits it into individual rules (sections)."
        why="Everything else (quality checks, test cases, audits) works rule by rule, so the document has to be broken down first."
      />

      <div className="upload-grid">
        <label className={busy ? "dropzone disabled" : "dropzone"}>
          <UploadIcon size={32} />
          <b>Choose a PDF to upload</b>
          <span className="muted">Works best with numbered headings like 1, 1.1, 1.1.1</span>
          <input
            type="file"
            accept="application/pdf"
            hidden
            disabled={!!busy}
            onChange={(e) => e.target.files[0] && onUpload(e.target.files[0])}
          />
        </label>

        <div className="dropzone alt">
          <FileIcon size={32} />
          <b>No PDF? Use the sample</b>
          <span className="muted">A blood-pressure monitor manual, version 1 and version 2</span>
          <button disabled={!!busy} onClick={onDemo}>Load sample manual</button>
        </div>
      </div>

      {documents.length > 0 && (
        <>
          <h3 className="section-title">Your documents</h3>
          <div className="doc-list">
            {documents.map((d) => (
              <button
                key={d.id}
                className={d.id === current?.id ? "doc active" : "doc"}
                onClick={() => onSelect(d.id)}
              >
                <FileIcon />
                <span className="doc-name">{d.title}</span>
                <span className="doc-meta">
                  {d.version} · {d.sections} sections
                </span>
              </button>
            ))}
          </div>
        </>
      )}

      {current && <NextStep label="Check requirement quality" onClick={onNext} />}
    </>
  );
}
