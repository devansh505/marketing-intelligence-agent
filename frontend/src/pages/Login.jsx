import { useState } from "react";
import { verifyToken } from "../services/api";

export default function Login({ onLogin }) {
  const [token, setToken] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    if (!token.trim()) {
      setError("Please enter your access token");
      return;
    }

    setLoading(true);

    try {
      const data = await verifyToken(token.trim());

      if (data.authenticated) {
        onLogin(token.trim());
      } else {
        setError("Authentication failed");
      }
    } catch (err) {
      setError(
        err.response?.status === 401
          ? "Invalid access token"
          : "Unable to connect to the server"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center text-white p-6">

      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl">

        <h1 className="text-3xl font-bold text-center">
          Marketing Intelligence
        </h1>

        <p className="text-slate-400 text-center mt-3">
          Your AI-powered marketing workspace
        </p>

        <form onSubmit={handleLogin} className="mt-8">

          <label className="text-sm text-slate-300">
            Access Token
          </label>

          <input
            type="password"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="Enter your access token"
            className="w-full mt-2 p-3 bg-slate-800 border border-slate-700 rounded-lg outline-none focus:border-blue-500"
          />

          {error && (
            <p className="text-red-400 text-sm mt-3">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-6 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 p-3 rounded-lg font-semibold"
          >
            {loading ? "Verifying..." : "Access Workspace"}
          </button>

        </form>

        <p className="text-xs text-slate-500 text-center mt-6">
          Secure and isolated client workspace
        </p>

      </div>
    </div>
  );
}
