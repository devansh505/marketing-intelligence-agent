
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

import {
  Database,
  ShieldCheck,
  AlertTriangle,
  ExternalLink,
} from "lucide-react";


function Markdown({ content }) {
  return (
    <div className="markdown-content">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        skipHtml
        components={{
          table: ({ children }) => (
            <div className="table-scroll">
              <table>{children}</table>
            </div>
          ),
          img: () => null,
          a: ({ children, href }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
            >
              {children}
              <ExternalLink
                size={12}
                className="inline ml-1"
              />
            </a>
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}


function extractCPA(content) {

  const match = content.match(
    /^\|\s*CPA\s*\|\s*([\d,.]+)\s*\|\s*([\d,.]+)\s*\|\s*([+-]?[\d.]+)%\s*\|/m
  );

  if (!match) return null;

  const previous = Number(
    match[1].replaceAll(",", "")
  );

  const current = Number(
    match[2].replaceAll(",", "")
  );

  const change = Number(match[3]);

  if (![previous, current, change].every(
    Number.isFinite
  )) return null;

  return { previous, current, change };
}


function CPAChart({ data }) {

  const increased = data.change > 0;

  const chartData = [
    {
      period: "Previous",
      cpa: data.previous,
    },
    {
      period: "Current",
      cpa: data.current,
    },
  ];

  return (
    <div className="analysis-dashboard">

      <h3>Cost per conversion</h3>

      <div className="analysis-metrics">

        <div className="analysis-metric">
          <span>Previous CPA</span>
          <strong>
            {data.previous.toFixed(2)}
          </strong>
        </div>

        <div className="analysis-metric">
          <span>Current CPA</span>
          <strong>
            {data.current.toFixed(2)}
          </strong>
        </div>

        <div className="analysis-metric">
          <span>Relative change</span>
          <strong
            style={{
              color: increased
                ? "#f87171"
                : data.change < 0
                  ? "#34d399"
                  : "#cbd5e1",
            }}
          >
            {increased ? "+" : ""}
            {data.change.toFixed(2)}%
          </strong>
        </div>

      </div>

      <div style={{ width: "100%", height: 220 }}>

        <ResponsiveContainer>

          <BarChart data={chartData}>

            <XAxis
              dataKey="period"
              stroke="#94a3b8"
            />

            <YAxis stroke="#94a3b8" />

            <Tooltip
              cursor={{ fill: "#1e293b" }}
              contentStyle={{
                background: "#111827",
                border: "1px solid #334155",
                borderRadius: 10,
              }}
              labelStyle={{ color: "#f8fafc" }}
              itemStyle={{ color: "#f8fafc" }}
            />

            <Bar
              dataKey="cpa"
              name="CPA"
              radius={[6, 6, 0, 0]}
              maxBarSize={90}
            >
              <Cell fill="#60a5fa" />
              <Cell
                fill={
                  increased
                    ? "#f87171"
                    : data.change < 0
                      ? "#34d399"
                      : "#94a3b8"
                }
              />
            </Bar>

          </BarChart>

        </ResponsiveContainer>

      </div>

      <p className="analysis-caption">
        Values reproduced from the analytical
        response. No additional estimates.
      </p>

    </div>
  );
}


export default function AnalysisResponse({
  content = "",
}) {

  const evidenceHeading =
    "### Executed analysis and source evidence";

  const verificationHeading =
    "### Independent tool verification";

  const evidenceStart =
    content.indexOf(evidenceHeading);

  const verificationStart =
    content.indexOf(verificationHeading);

  const canSeparate =
    evidenceStart >= 0 &&
    verificationStart > evidenceStart;

  const main = canSeparate
    ? content.slice(0, evidenceStart)
    : content;

  const evidence = canSeparate
    ? content.slice(
        evidenceStart,
        verificationStart
      )
    : "";

  const verification = canSeparate
    ? content.slice(verificationStart)
    : "";

  const passed = Number(
    content.match(
      /- Passed checks:\s*(\d+)/
    )?.[1] || 0
  );

  const failed = Number(
    content.match(
      /- Failed checks:\s*(\d+)/
    )?.[1] || 0
  );

  const unchecked = Number(
    content.match(
      /- Not checked:\s*(\d+)/
    )?.[1] || 0
  );

  const insufficient = Number(
    content.match(
      /- Insufficient data:\s*(\d+)/
    )?.[1] || 0
  );

  const verified =
    passed > 0 &&
    failed === 0 &&
    unchecked === 0 &&
    insufficient === 0 &&
    !content.includes(
      "Unverified analytical results withheld"
    );

  const cpa = verified
    ? extractCPA(main)
    : null;

  return (
    <div className="analysis-response">

      {cpa && <CPAChart data={cpa} />}

      <Markdown content={main} />

      {verification && (

        <details
          className="analysis-details"
          open
        >

          <summary>

            {verified ? (
              <ShieldCheck
                size={20}
                color="#34d399"
              />
            ) : (
              <AlertTriangle
                size={20}
                color="#fbbf24"
              />
            )}

            <div>
              <strong>
                {verified
                  ? "Tool verification passed"
                  : "Review verification results"}
              </strong>

              <small>
                {passed} passed · {failed} failed
                {" · "}
                {unchecked} unchecked
                {" · "}
                {insufficient} insufficient data
              </small>
            </div>

          </summary>

          <div className="analysis-detail-body">
            <Markdown content={verification} />
          </div>

        </details>

      )}

      {evidence && (

        <details className="analysis-details">

          <summary>

            <Database
              size={20}
              color="#93c5fd"
            />

            <div>
              <strong>
                View source evidence
              </strong>

              <small>
                Source IDs, filters, formulas
                and executed tool parameters
              </small>
            </div>

          </summary>

          <div className="analysis-detail-body">
            <Markdown content={evidence} />
          </div>

        </details>

      )}

    </div>
  );
}
