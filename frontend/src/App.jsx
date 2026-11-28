import { useEffect, useState } from "react";
import {
  getDocuments,
  getSections,
  getTraceability,
  loadDemo,
  uploadPdf,
  generateTestcases,
  reviewRequirements,
  compareVersions,
} from "./api";
import Home from "./pages/Home";
import Workspace from "./pages/Workspace";

// How many AI calls one button click may make (protects the free quota)
const BATCH = 3;

// "#/workspace" -> workspace page, anything else -> home page
const pageFromHash = () => (window.location.hash.startsWith("#/workspace") ? "workspace" : "home");

export default function App() {
  const [page, setPage] = useState(pageFromHash());
  const [step, setStep] = useState("upload");
  const [documents, setDocuments] = useState([]);
  const [docId, setDocId] = useState(null);
  const [sections, setSections] = useState([]);
  const [matrix, setMatrix] = useState(null);
  const [oldId, setOldId] = useState("");
  const [report, setReport] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");

  const current = documents.find((d) => d.id === docId);

  // Keep the page in the URL so the browser Back button works
  useEffect(() => {
    const onHash = () => setPage(pageFromHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  const navigate = (to) => {
    window.location.hash = to === "workspace" ? "#/workspace" : "#/";
    window.scrollTo(0, 0);
  };

  // Load the document list once when the page opens
  useEffect(() => {
    refreshDocuments().then((docs) => {
      if (docs[0]) {
        setDocId(docs[0].id);
        setStep("quality");
      }
    });
  }, []);

  // When a different document is chosen, load its data
  useEffect(() => {
    if (!docId) return;
    setReport(null);
    // Suggest the previous version for comparison
    const doc = documents.find((d) => d.id === docId);
    const older = documents.find((d) => d.title === doc?.title && d.id < docId);
    setOldId(older ? String(older.id) : "");
    refreshDocument();
  }, [docId]);

  async function refreshDocuments() {
    try {
      const docs = await getDocuments();
      setDocuments(docs);
      return docs;
    } catch {
      setError("Cannot reach the TraceMed server. Is the backend running?");
      return [];
    }
  }

  async function refreshDocument(id = docId) {
    const [secs, mat] = await Promise.all([getSections(id), getTraceability(id)]);
    setSections(secs);
    setMatrix(mat);
  }

  // Runs any action with a loading message, error handling and a success toast
  async function run(message, action) {
    setError("");
    setBusy(message);
    try {
      const done = await action();
      if (done) {
        setToast(done);
        setTimeout(() => setToast(""), 4000);
      }
    } catch (e) {
      setError(e.message);
    }
    setBusy("");
  }

  const handleDemo = () =>
    run("Loading the sample blood-pressure monitor manual...", async () => {
      const loaded = await loadDemo();
      const docs = await refreshDocuments();
      const newest = loaded[loaded.length - 1].document_id;
      setDocId(newest);
      setOldId(String(loaded[0].document_id));
      setStep("quality");
      navigate("workspace");
      return `Sample loaded: ${docs.length} documents ready`;
    });

  const handleUpload = (file) =>
    run(`Reading ${file.name}...`, async () => {
      const res = await uploadPdf(file);
      await refreshDocuments();
      setDocId(res.document_id);
      setStep("quality");
      return `${res.filename} read: ${res.sections} sections found`;
    });

  const handleGenerateOne = (sectionId) =>
    run("AI is writing the test case (about 30 seconds)...", async () => {
      const res = await generateTestcases(docId, { sectionId });
      await refreshDocument();
      return res.testcases_generated ? "Test case written" : "No test case was written. Check the AI key.";
    });

  const handleGenerateBatch = () =>
    run(`AI is writing up to ${BATCH} test cases, high risk first (about 1–2 minutes)...`, async () => {
      const res = await generateTestcases(docId, { limit: BATCH });
      await refreshDocument();
      return `${res.testcases_generated} test case(s) written`;
    });

  const handleReview = () =>
    run(`AI is reviewing up to ${BATCH} vague requirements...`, async () => {
      const res = await reviewRequirements(docId, BATCH);
      await refreshDocument();
      return `${res.ai_reviewed_now} requirement(s) reviewed`;
    });

  const handleCompare = () =>
    run("Comparing versions...", async () => {
      const res = await compareVersions(oldId, docId);
      setReport(res);
      await refreshDocument();
      return `${res.modified.length} changed, ${res.added.length} new, ${res.deleted.length} removed`;
    });

  return (
    <div className="app">
      <header className="topbar">
        <button className="brand" onClick={() => navigate("home")}>
          <span className="logo">TM</span>
          <span className="brand-name">TraceMed AI</span>
        </button>
        <nav className="nav">
          <button className={page === "home" ? "nav-link active" : "nav-link"} onClick={() => navigate("home")}>
            Why TraceMed
          </button>
          <button
            className={page === "workspace" ? "nav-link active" : "nav-link"}
            onClick={() => navigate("workspace")}
          >
            Workspace
          </button>
        </nav>
      </header>

      {(busy || error || toast) && (
        <div className="status-bar">
          {busy && <div className="notice"><span className="spinner" /> {busy}</div>}
          {!busy && error && <div className="notice error">{error}</div>}
          {!busy && !error && toast && <div className="notice success">{toast}</div>}
        </div>
      )}

      {page === "home" ? (
        <Home
          onTryDemo={handleDemo}
          onOpenWorkspace={() => navigate("workspace")}
          hasDocuments={documents.length > 0}
          busy={busy}
        />
      ) : (
        <Workspace
          step={step}
          setStep={setStep}
          documents={documents}
          current={current}
          sections={sections}
          matrix={matrix}
          report={report}
          oldId={oldId}
          setOldId={setOldId}
          busy={busy}
          batch={BATCH}
          onSelectDoc={setDocId}
          onDemo={handleDemo}
          onUpload={handleUpload}
          onReview={handleReview}
          onGenerateOne={handleGenerateOne}
          onGenerateBatch={handleGenerateBatch}
          onCompare={handleCompare}
        />
      )}
    </div>
  );
}
