
import axios from "axios";

const BASE_URL =
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8080";

const api = axios.create({
  baseURL: BASE_URL,
});

const auth = (token) => ({
  Authorization: `Bearer ${token}`,
});

export const verifyToken = async (token) => {
  const response = await api.get("/auth/verify", {
    headers: auth(token),
  });

  return response.data;
};

export const getHistory = async (token, sessionId) => {
  const response = await api.get("/chat/history", {
    params: { session_id: sessionId },
    headers: auth(token),
  });
  return response.data;
};

export const sendMessage = async (
  token,
  sessionId,
  message,
  onEvent = () => {}
) => {
  const response = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...auth(token),
    },
    body: JSON.stringify({
      session_id: sessionId,
      message,
    }),
  });

  if (!response.ok) {
    const error = new Error("Request failed");
    error.response = { status: response.status };
    throw error;
  }

  if (!response.body) {
    throw new Error("Streaming unavailable");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";
  let answer = "";
  let completed = false;

  const processEvent = (block) => {
    const data = block
      .split("\n")
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).trim())
      .join("\n");

    if (!data) return;

    const event = JSON.parse(data);

    if (event.type === "error") {
      throw new Error(event.message);
    }

    if (event.type === "answer") {
      answer = event.answer;
    }

    if (event.type === "done") {
      completed = true;
    }

    onEvent(event);
  };

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) {
        buffer += decoder.decode();

        if (buffer.trim()) {
          processEvent(buffer);
        }

        break;
      }

      buffer += decoder.decode(value, {
        stream: true,
      });

      const events = buffer.split("\n\n");
      buffer = events.pop() || "";

      for (const event of events) {
        processEvent(event);
      }
    }

    if (!completed) {
      throw new Error("Stream ended unexpectedly");
    }

    return { answer };
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
};

export const checkHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};

export const saveReport = async (
  token,
  sessionId,
  title
) => {
  const response = await api.post(
    "/reports",
    {
      session_id: sessionId,
      title,
    },
    {
      headers: auth(token),
    }
  );

  return response.data;
};

export const listReports = async (token) => {
  const response = await api.get("/reports", {
    headers: auth(token),
  });

  return response.data.reports;
};

export const getReport = async (
  token,
  reportId
) => {
  const response = await api.get(
    `/reports/${encodeURIComponent(reportId)}`,
    {
      headers: auth(token),
    }
  );

  return response.data;
};

export const downloadReport = async (
  token,
  reportId
) => {
  const response = await api.get(
    `/reports/${encodeURIComponent(reportId)}/download`,
    {
      headers: auth(token),
      responseType: "blob",
    }
  );

  const url = URL.createObjectURL(response.data);
  const link = document.createElement("a");

  link.href = url;
  link.download = `report-${reportId}.md`;

  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
};

export default api;

