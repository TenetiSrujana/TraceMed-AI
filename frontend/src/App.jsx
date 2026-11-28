import { useEffect, useState } from "react";
import {
  getDocuments,
  getSections,
  uploadPdf,
  generateTestcases,
  compareVersions,
} from "./api";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [sections, setSections] = useState([]);
  const [file, setFile] = useState(null);
  const [limit, setLimit] = useState(3);
  const [oldId, setOldId] = useState("");
  const [newId, setNewId] = useState("");
  const [report, setReport] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  // Load the document list once when the page opens
  useEffect(() => {
    refreshDocuments();
  }, []);

  // Load sections whenever a different document is selected
  useEffect(() => {
    if (selectedId) getSections(selectedId).then(setSections).catch(showError);
  }, [selectedId]);

  function showError(e) {
    setError(e.message);
    setBusy("");
  }

  async function refreshDocuments() {
    try {
      setDocuments(await getDocuments());
    } catch (e) {
      showError(e);
    }
  }

  // Runs any API action with a loading message and error handling
  async function run(message, action) {
    setError("");
    setBusy(message);
    try {
      await action();
    } catch (e) {
      showError(e);
    }
    setBusy("");
  }

  const handleUpload = () =>
    run("Parsing PDF...", async () => {
      const res = await uploadPdf(file);
      await refreshDocuments();
      setSelectedId(res.document_id);
    });

  const handleGenerate = () =>
    run("Generating test cases with Gemini...", async () => {
      await generateTestcases(selectedId, limit);
      setSections(await getSections(selectedId));
    });

  const handleCompare = () =>
    run("Comparing versions...", async () => {
      setReport(await compareVersions(oldId, newId));
      if (selectedId) setSections(await getSections(selectedId));
    });

  return (
    <div className="page">
      <header>
        <h1>TraceMed AI</h1>
        <p>Requirement traceability and AI test-case generation</p>
      </header>

      {busy && <div className="notice">{busy}</div>}
      {error && <div className="notice error">{error}</div>}

      <div className="grid">
        {/* 1. Upload */}
        <section className="card">
          <h2>1. Upload requirement PDF</h2>
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setFile(e.target.files[0])}
          />
          <button disabled={!file || busy} onClick={handleUpload}>
            Upload and parse
          </button>
        </section>

        {/* 2. Compare versions */}
        <section className="card">
          <h2>2. Compare two versions</h2>
          <div className="row">
            <DocSelect label="Old" docs={documents} value={oldId} onChange={setOldId} />
            <DocSelect label="New" docs={documents} value={newId} onChange={setNewId} />
          </div>
          <button disabled={!oldId || !newId || busy} onClick={handleCompare}>
            Compare
          </button>

          {report && (
            <div className="report">
              <span className="pill added">{report.added.length} added</span>
              <span className="pill modified">{report.modified.length} modified</span>
              <span className="pill deleted">{report.deleted.length} deleted</span>
              <span className="pill">{report.unchanged_count} unchanged</span>
              <p>
                <b>{report.testcases_marked_stale}</b> test case(s) marked stale.
                Regenerate only {report.sections_needing_testcases.length} section(s).
              </p>
              <ul>
                {report.modified.map((t) => <li key={t}>Modified: {t}</li>)}
                {report.added.map((t) => <li key={t}>Added: {t}</li>)}
              </ul>
            </div>
          )}
        </section>
      </div>

      {/* 3. Documents and their sections */}
      <section className="card">
        <h2>3. Documents</h2>
        <div className="row">
          {documents.map((d) => (
            <button
              key={d.id}
              className={d.id === selectedId ? "tab active" : "tab"}
              onClick={() => setSelectedId(d.id)}
            >
              #{d.id} {d.title || "Untitled"} ({d.sections})
            </button>
          ))}
          {documents.length === 0 && <p>No documents yet. Upload a PDF.</p>}
        </div>

        {selectedId && (
          <>
            <div className="row">
              <label>
                Sections to process:{" "}
                <input
                  type="number"
                  min="1"
                  value={limit}
                  onChange={(e) => setLimit(e.target.value)}
                />
              </label>
              <button disabled={busy} onClick={handleGenerate}>
                Generate test cases
              </button>
            </div>

            {sections.map((s) => (
              <SectionItem key={s.id} section={s} />
            ))}
          </>
        )}
      </section>
    </div>
  );
}

function DocSelect({ label, docs, value, onChange }) {
  return (
    <label>
      {label}:{" "}
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">Select</option>
        {docs.map((d) => (
          <option key={d.id} value={d.id}>
            #{d.id} {d.title}
          </option>
        ))}
      </select>
    </label>
  );
}

function SectionItem({ section }) {
  return (
    <details className="section" style={{ marginLeft: (section.level - 1) * 16 }}>
      <summary>
        {section.title}
        <span className="meta"> page {section.page}</span>
        {section.testcases.length > 0 && (
          <span className="pill">{section.testcases.length} test case(s)</span>
        )}
        {section.testcases.some((t) => t.stale) && (
          <span className="pill deleted">stale</span>
        )}
      </summary>

      {section.content && <p className="content">{section.content}</p>}

      {section.testcases.map((tc) => (
        <pre key={tc.id} className={tc.stale ? "testcase stale" : "testcase"}>
          {tc.text}
        </pre>
      ))}
    </details>
  );
}
