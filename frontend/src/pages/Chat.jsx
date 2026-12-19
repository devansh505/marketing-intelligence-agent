import AnalysisResponse from "../components/AnalysisResponse.jsx";

import { useState, useEffect, useRef } from "react";
import Reports from "../components/Reports";

import {
  sendMessage,
  getHistory,
  verifyToken,
  saveReport,
  downloadReport,
} from "../services/api";

export default function Chat({ token, onLogout }) {

  const [client, setClient] = useState("");
  const [session, setSession] = useState(
    ""
  );

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState([]);
  const [error, setError] = useState("");
  const [sidebar, setSidebar] = useState(false);
  const [copied, setCopied] = useState(null);

  const [view, setView] = useState("chat");
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(null);
  const [notice, setNotice] = useState("");
  const [reportTitle, setReportTitle] = useState("");
  const [showSave, setShowSave] = useState(false);

  const bottom = useRef(null);
  const inputRef = useRef(null);
  const busy = useRef(false);
  const latestRequest = useRef(0);
  const savingRef = useRef(false);

  useEffect(() => {
    let active = true;
    verifyToken(token)
      .then(async ({ client_id }) => {
        if (!active) return;
        const key = "chat-session-" + client_id;
        const existing = sessionStorage.getItem(key);
        const id = existing || crypto.randomUUID();
        sessionStorage.setItem(key, id);
        const history = existing ? await getHistory(token, id) : [];
        if (!active) return;
        setSession(id);
        setMessages(history);
        setClient(client_id);
      })
      .catch(() => {
        if (active) onLogout();
      });
    return () => { active = false; };
  }, [token, onLogout]);

  useEffect(() => {
    if (view === "chat") {
      bottom.current?.scrollIntoView({
        behavior: "smooth",
      });
    }
  }, [messages, loading, error, progress, view]);

  const newChat = () => {
    if (busy.current || savingRef.current) return;

    const id = crypto.randomUUID();
    sessionStorage.setItem("chat-session-" + client, id);
    setSession(id);
    setMessages([]);
    setProgress([]);
    setInput("");
    setError("");
    setCopied(null);
    setSaved(null);
    setNotice("");
    setShowSave(false);
    setReportTitle("");
    setView("chat");
    setSidebar(false);

    inputRef.current?.focus();
  };

  const changeView = (next) => {
    if (busy.current || savingRef.current) return;

    setView(next);
    setSidebar(false);
    setError("");
  };

  const copyResponse = async (content, index) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(index);
    } catch {
      setError("Unable to copy the response.");
    }
  };

  const latest = messages[messages.length - 1];

  const eligible =
    !loading &&
    latest?.role === "assistant" &&
    latest.content.includes(
      "### Independent tool verification"
    ) &&
    latest.content.includes("- Failed checks: 0") &&
    latest.content.includes("- Not checked: 0") &&
    /- Passed checks: [1-9]\d*/.test(latest.content) &&
    !latest.content.includes(
      "Unverified analytical results withheld"
    ) &&
    (
      !latest.content.includes(
        "### Investigation completeness"
      ) ||
      latest.content.includes("Missing analyses: 0")
    );

  const handleSave = async () => {
    if (
      !eligible ||
      busy.current ||
      savingRef.current ||
      saved
    ) return;

    if (!reportTitle.trim()) {
      setError("Please enter a report title.");
      return;
    }

    savingRef.current = true;
    setSaving(true);
    setError("");
    setNotice("");

    try {
      const report = await saveReport(
        token,
        session,
        reportTitle.trim()
      );

      setSaved(report);
      setShowSave(false);
      setNotice("Report saved successfully.");

    } catch (err) {
      if (err.response?.status === 401) {
        onLogout();
      } else {
        setError(
          typeof err.response?.data?.detail === "string"
            ? err.response.data.detail
            : "Unable to save this investigation."
        );
      }
    } finally {
      savingRef.current = false;
      setSaving(false);
    }
  };

  const handleDownload = async () => {
    if (!saved) return;

    try {
      await downloadReport(token, saved.report_id);
    } catch (err) {
      if (err.response?.status === 401) {
        onLogout();
      } else {
        setError("Unable to download report.");
      }
    }
  };

  const send = async (e) => {
    e.preventDefault();

    if (
      !input.trim() ||
      !client ||
      savingRef.current
    ) return;

    const question = input.trim();
    const requestId = ++latestRequest.current;
    const redirecting = busy.current;

    busy.current = true;

    setLoading(true);
    setProgress(
      redirecting ? ["Requesting redirection..."] : []
    );

    setInput("");
    setError("");
    setNotice("");
    setSaved(null);
    setShowSave(false);
    setReportTitle("");

    setMessages((prev) => [
      ...prev,
      { role: "user", content: question },
    ]);

    try {
      const data = await sendMessage(
        token,
        session,
        question,
        (event) => {
          if (requestId !== latestRequest.current) return;

          if (event.type === "progress") {
            setProgress((previous) => [
              ...previous,
              event.message,
            ]);
          }
        }
      );

      if (requestId !== latestRequest.current) return;

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);

    } catch (err) {
      if (requestId !== latestRequest.current) return;

      if (err.response?.status === 401) {
        onLogout();
      } else {
        setError(
          "Unable to get a response. Please try again."
        );
        setInput(question);
      }

    } finally {
      if (requestId === latestRequest.current) {
        busy.current = false;
        setLoading(false);
      }
    }
  };

  const suggestions = [
    {
      icon: "W",
      title: "Public web research",
      question:
        "Search online for Google Ads conversion counting methods and official documentation.",
    },

    {
      icon: "↗",
      title: "Campaign performance",
      question:
        "Show my Google Ads performance for the latest complete week.",
    },
    {
      icon: "⇄",
      title: "Compare performance",
      question:
        "Compare Search CPA for the latest complete week and the previous week.",
    },
    {
      icon: "$",
      title: "Cost per conversion",
      question:
        "What was my cost per conversion last week?",
    },
    {
      icon: "◎",
      title: "Website analytics",
      question:
        "Compare Google CPC website traffic for the latest two complete weeks.",
    },
  ];

  return (
    <div className="marketing-chat">

      {sidebar && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebar(false)}
        />
      )}

      <aside
        className={`chat-sidebar ${
          sidebar ? "sidebar-open" : ""
        }`}
      >

        <div className="brand">
          <div className="brand-logo">M</div>

          <div>
            <h1>Marketing AI</h1>
            <p>Intelligence workspace</p>
          </div>
        </div>

        <button
          className="new-chat-button"
          onClick={newChat}
          disabled={loading || saving}
        >
          <span>+</span> New conversation
        </button>

        <div className="sidebar-label">
          WORKSPACE
        </div>

        <button
          className={`workspace-item w-full text-left ${
            view === "chat" ? "bg-slate-800" : ""
          }`}
          disabled={loading || saving}
          onClick={() => changeView("chat")}
        >
          <span className="status-dot" />
          Marketing assistant
        </button>

        <button
          className={`workspace-item w-full text-left ${
            view === "reports" ? "bg-slate-800" : ""
          }`}
          disabled={loading || saving}
          onClick={() => changeView("reports")}
        >
          <span>▤</span> Saved Reports
        </button>

        <div className="sidebar-label">
          CURRENT CONVERSATION
        </div>

        <div className="conversation-item">
          {messages.length
            ? messages[0].content.slice(0, 45)
            : "New conversation"}
        </div>

        <div className="sidebar-bottom">

          <div className="client-card">

            <div className="client-avatar">
              {client
                ? client[0].toUpperCase()
                : "?"}
            </div>

            <div>
              <strong>
                {client.toUpperCase() || "Verifying"}
              </strong>
              <p>Authenticated client</p>
            </div>

            <span className="status-dot" />

          </div>

          <button
            className="logout-button"
            onClick={onLogout}
          >
            Sign out
          </button>

        </div>

      </aside>

      <main className="chat-main">

        <header className="chat-header">

          <button
            className="mobile-menu"
            aria-label="Toggle sidebar"
            onClick={() => setSidebar(!sidebar)}
          >
            ☰
          </button>

          <div>
            <h2>Marketing Intelligence Agent</h2>
            <p>
              {view === "reports"
                ? "Saved investigation reports"
                : "Google Ads & Google Analytics"}
            </p>
          </div>

          <div className="secure-badge">
            <span className="status-dot" />

            {client
              ? "Secure workspace"
              : "Verifying"}
          </div>

        </header>

        {view === "reports" ? (

          <div className="chat-scroll">
            <Reports
              token={token}
              onLogout={onLogout}
            />
          </div>

        ) : (

          <>

            <div className="chat-scroll">

              {messages.length === 0 && (

                <div className="welcome-screen">

                  <div className="welcome-logo">M</div>

                  <div className="welcome-label">
                    YOUR AI MARKETING ANALYST
                  </div>

                  <h1>
                    Turn marketing data into insights.
                  </h1>

                  <p className="welcome-description">
                    Analyze campaigns, compare performance
                    and discover opportunities using
                    your marketing data.
                  </p>

                  <div className="suggestion-grid">

                    {suggestions.map((item) => (

                      <button
                        key={item.title}
                        className="suggestion-card"
                        onClick={() => {
                          setInput(item.question);
                          inputRef.current?.focus();
                        }}
                      >
                        <span className="suggestion-icon">
                          {item.icon}
                        </span>

                        <strong>{item.title}</strong>

                        <p>{item.question}</p>

                      </button>

                    ))}

                  </div>

                  <p className="privacy-note">
                    Your workspace is restricted to
                    your authorized client data.
                  </p>

                </div>

              )}

              <div className="message-container">

                {messages.map((msg, i) => (

                  <div
                    key={i}
                    className={`message-row ${msg.role}`}
                  >

                    {msg.role === "assistant" && (
                      <div className="assistant-avatar">
                        M
                      </div>
                    )}

                    <div className="message-body">

                      <div className="message-label">
                        {msg.role === "user"
                          ? "You"
                          : "Marketing AI"}
                      </div>

                      {msg.role === "assistant" ? (

                        <>

                          <AnalysisResponse content={msg.content} />

                          <div className="flex flex-wrap gap-3 mt-3">

                            <button
                              className="copy-button"
                              onClick={() =>
                                copyResponse(msg.content, i)
                              }
                            >
                              {copied === i
                                ? "✓ Copied"
                                : "Copy response"}
                            </button>

                            {i === messages.length - 1 &&
                              eligible && !saved && (

                                <button
                                  className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm"
                                  disabled={saving}
                                  onClick={() => {
                                    setReportTitle(
                                      "Marketing Investigation - " +
                                      new Date().toLocaleDateString()
                                    );
                                    setShowSave(true);
                                  }}
                                >
                                  Save Report
                                </button>

                              )}

                            {i === messages.length - 1 &&
                              saved && (

                                <button
                                  className="border border-slate-600 px-4 py-2 rounded-lg text-sm"
                                  onClick={handleDownload}
                                >
                                  Download Report
                                </button>

                              )}

                          </div>

                          {i === messages.length - 1 &&
                            eligible &&
                            showSave &&
                            !saved && (

                              <div className="mt-4 p-4 border border-slate-700 bg-slate-900 rounded-xl">

                                <label className="text-sm font-medium">
                                  Report title
                                </label>

                                <input
                                  className="w-full mt-2 p-3 rounded-lg bg-slate-800 border border-slate-600"
                                  value={reportTitle}
                                  maxLength={200}
                                  disabled={saving}
                                  onChange={(e) =>
                                    setReportTitle(e.target.value)
                                  }
                                />

                                <p className="text-xs text-slate-400 mt-2">
                                  This investigation will be
                                  saved as a client report draft.
                                </p>

                                <div className="flex gap-3 mt-3">

                                  <button
                                    className="bg-blue-600 px-4 py-2 rounded-lg text-sm"
                                    disabled={
                                      saving ||
                                      !reportTitle.trim()
                                    }
                                    onClick={handleSave}
                                  >
                                    {saving
                                      ? "Saving..."
                                      : "Confirm Save"}
                                  </button>

                                  <button
                                    className="copy-button"
                                    disabled={saving}
                                    onClick={() =>
                                      setShowSave(false)
                                    }
                                  >
                                    Cancel
                                  </button>

                                </div>

                              </div>

                            )}

                        </>

                      ) : (

                        <div className="user-message">
                          {msg.content}
                        </div>

                      )}

                    </div>

                  </div>

                ))}

                {loading && (

                  <div className="message-row assistant">

                    <div className="assistant-avatar">
                      M
                    </div>

                    <div className="message-body">

                      <div className="message-label">
                        Marketing AI
                      </div>

                      <div className="loading-indicator">

                        <div className="loading-dots">
                          <span />
                          <span />
                          <span />
                        </div>

                        <div>
                          {progress.length === 0
                            ? "Connecting to your workspace..."
                            : progress.map((item, index) => (
                                <div key={index}>
                                  {index === progress.length - 1
                                    ? "● "
                                    : "✓ "}
                                  {item}
                                </div>
                              ))}
                        </div>

                      </div>

                    </div>

                  </div>

                )}

                {notice && (
                  <div
                    className="text-green-400 text-sm p-3"
                    role="status"
                  >
                    {notice}
                  </div>
                )}

                {error && (
                  <div className="chat-error" role="alert">
                    {error}
                  </div>
                )}

                <div ref={bottom} />

              </div>

            </div>

            <div className="composer-area">

              <form
                className="chat-composer"
                onSubmit={send}
              >

                <textarea
                  ref={inputRef}
                  rows={2}
                  value={input}
                  disabled={saving}
                  onChange={(e) =>
                    setInput(e.target.value)
                  }
                  placeholder="Ask anything about your marketing data..."
                  aria-label="Your question"
                  onKeyDown={(e) => {
                    if (
                      e.key === "Enter" &&
                      !e.shiftKey &&
                      !e.nativeEvent.isComposing
                    ) {
                      e.preventDefault();
                      send(e);
                    }
                  }}
                />

                <div className="composer-footer">

                  <span>
                    Enter to send · Shift + Enter for new line
                  </span>

                  <button
                    type="submit"
                    disabled={
                      !input.trim() ||
                      !client ||
                      saving
                    }
                    className="send-button"
                  >
                    {loading ? "Redirect" : "Send ↑"}
                  </button>

                </div>

              </form>

              <p className="composer-note">
                AI-generated insights. Verify important
                business decisions against source data.
              </p>

            </div>

          </>

        )}

      </main>

    </div>
  );
}
