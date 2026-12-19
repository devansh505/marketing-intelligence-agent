import AnalysisResponse from "./AnalysisResponse.jsx";

import { useEffect, useState } from "react";
import {
  listReports,
  getReport,
  downloadReport,
} from "../services/api";

export default function Reports({
  token,
  onLogout,
}) {
  const [reports, setReports] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [working, setWorking] = useState(false);

  const handleError = (err) => {
    if (err.response?.status === 401) {
      onLogout();
    } else {
      setError(
        typeof err.response?.data?.detail === "string"
          ? err.response.data.detail
          : "Unable to process report request."
      );
    }
  };

  useEffect(() => {
    let active = true;

    listReports(token)
      .then((data) => {
        if (active) setReports(data);
      })
      .catch((err) => {
        if (!active) return;

        if (err.response?.status === 401) {
          onLogout();
        } else {
          setError("Unable to load saved reports.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [token, onLogout]);

  const open = async (id) => {
    setWorking(true);
    setError("");

    try {
      setSelected(await getReport(token, id));
    } catch (err) {
      handleError(err);
    } finally {
      setWorking(false);
    }
  };

  const download = async (id) => {
    setWorking(true);
    setError("");

    try {
      await downloadReport(token, id);
    } catch (err) {
      handleError(err);
    } finally {
      setWorking(false);
    }
  };

  return (
    <div className="w-full max-w-5xl mx-auto p-6 text-slate-100">

      <div className="mb-6">
        <h1 className="text-2xl font-bold">
          Saved Reports
        </h1>

        <p className="text-sm text-slate-400 mt-2">
          Your client's saved investigation drafts.
        </p>
      </div>

      {error && (
        <div className="chat-error" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-slate-400">
          Loading reports...
        </p>
      ) : selected ? (
        <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">

          <div className="flex flex-wrap gap-3 mb-5">
            <button
              className="copy-button"
              onClick={() => setSelected(null)}
              disabled={working}
            >
              Back to reports
            </button>

            <button
              className="bg-blue-600 rounded-lg px-4 py-2 text-sm"
              disabled={working}
              onClick={() =>
                download(selected.report_id)
              }
            >
              Download Markdown
            </button>
          </div>

          <h2 className="text-xl font-semibold">
            {selected.title}
          </h2>

          <p className="text-sm text-slate-400 my-3">
            Draft | {selected.client_id.toUpperCase()}
            {" | "}
            {new Date(
              selected.created_at
            ).toLocaleString()}
          </p>

          <AnalysisResponse content={selected.content} />
        </div>
      ) : reports.length === 0 ? (
        <div className="border border-slate-700 rounded-xl p-8 text-center">
          <h2 className="font-semibold">
            No saved reports yet
          </h2>

          <p className="text-slate-400 text-sm mt-2">
            Complete an investigation and select
            Save Report to create your first draft.
          </p>
        </div>
      ) : (
        <div className="space-y-3">

          {reports.map((report) => (
            <div
              key={report.report_id}
              className="bg-slate-900 border border-slate-700 rounded-xl p-4"
            >
              <h3 className="font-semibold">
                {report.title}
              </h3>

              <p className="text-xs text-slate-400 mt-2">
                Draft | {new Date(
                  report.created_at
                ).toLocaleString()}
              </p>

              <div className="flex flex-wrap gap-3 mt-4">

                <button
                  className="bg-blue-600 px-4 py-2 rounded-lg text-sm"
                  disabled={working}
                  onClick={() => open(report.report_id)}
                >
                  View Report
                </button>

                <button
                  className="border border-slate-600 px-4 py-2 rounded-lg text-sm"
                  disabled={working}
                  onClick={() =>
                    download(report.report_id)
                  }
                >
                  Download
                </button>

              </div>
            </div>
          ))}

        </div>
      )}

    </div>
  );
}
