import { traceabilityCsvUrl } from "../../api";
import { DownloadIcon } from "../icons";
import { Pill, RiskPill, StepHeader } from "../ui";

const STATUS_TONE = { Covered: "green", Outdated: "red", "Not covered": "neutral" };
const QUALITY_TONE = { OK: "green", "Vague wording": "amber", "Not testable": "red" };

export default function ExportStep({ documentId, matrix }) {
  if (!matrix) return null;

  return (
    <>
      <StepHeader
        number={5}
        title="Export the audit sheet"
        what="The traceability matrix links every requirement to its test case and status. Download it as a CSV that opens in Excel."
        why="Regulators (for example FDA and CDSCO audits) expect proof that every requirement was tested. Teams usually build this table by hand."
      />

      <div className="toolbar">
        <div className="score">
          <b>{matrix.coverage_percent}%</b>
          <span>
            covered ({matrix.covered} of {matrix.total}) · high risk {matrix.high_risk_covered} of{" "}
            {matrix.high_risk_total}
          </span>
        </div>
        <a className="button" href={traceabilityCsvUrl(documentId)}>
          <DownloadIcon size={16} /> Download for Excel (CSV)
        </a>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Requirement</th>
              <th>Title</th>
              <th>Risk</th>
              <th>Quality</th>
              <th>Test case</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {matrix.rows.map((r) => (
              <tr key={r.section_id}>
                <td className="mono">{r.requirement_id}</td>
                <td>{r.title.replace(/^[\d.]+\s*/, "")}</td>
                <td><RiskPill risk={r.risk} /></td>
                <td>
                  <Pill tone={QUALITY_TONE[r.quality]} title={r.vague_words}>
                    {r.quality}
                  </Pill>
                </td>
                <td className="mono">{r.test_cases || "—"}</td>
                <td>
                  <Pill tone={STATUS_TONE[r.status]}>{r.status}</Pill>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
