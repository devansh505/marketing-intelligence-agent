
import { useState, useCallback } from "react";
import Login from "./pages/Login.jsx";
import Chat from "./pages/Chat.jsx";

function App() {
  const [token, setToken] = useState("");

  const logout = useCallback(() => {
    setToken("");
  }, []);

  if (!token) {
    return <Login onLogin={setToken} />;
  }

  return <Chat token={token} onLogout={logout} />;
}

export default App;
