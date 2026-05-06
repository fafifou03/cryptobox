import { Loader2, LogOut, RefreshCw, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";

import { extractApiError, getAdminLogs, loginAdmin } from "../api.js";
import AnimatedPage from "../components/AnimatedPage.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusCard from "../components/StatusCard.jsx";

const SESSION_KEY = "cryptobox_admin_token";

function shortToken(token) {
  if (!token) return "-";
  return token.length > 14 ? `${token.slice(0, 8)}...${token.slice(-4)}` : token;
}

export default function Admin() {
  const [token, setToken] = useState(() => sessionStorage.getItem(SESSION_KEY) || "");
  const [password, setPassword] = useState("");
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadLogs(activeToken = token) {
    if (!activeToken) return;
    setLoading(true);
    setError("");
    try {
      setLogs(await getAdminLogs(activeToken));
    } catch (apiError) {
      setError(await extractApiError(apiError));
      sessionStorage.removeItem(SESSION_KEY);
      setToken("");
    } finally {
      setLoading(false);
    }
  }

  async function handleLogin(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const response = await loginAdmin(password);
      sessionStorage.setItem(SESSION_KEY, response.token);
      setToken(response.token);
      setPassword("");
      await loadLogs(response.token);
    } catch (apiError) {
      setError(await extractApiError(apiError));
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    sessionStorage.removeItem(SESSION_KEY);
    setToken("");
    setLogs([]);
  }

  useEffect(() => {
    if (token) loadLogs(token);
  }, []);

  return (
    <AnimatedPage className="work-page admin-page">
      <section className="page-head">
        <span className="kicker">Admin</span>
        <h1>Journaux</h1>
        <p>Accès protégé aux derniers événements.</p>
      </section>

      {!token ? (
        <form className="transfer-panel login-panel" onSubmit={handleLogin}>
          <span className="login-icon">
            <ShieldCheck size={22} />
          </span>
          <PasswordInput value={password} onChange={setPassword} label="Mot de passe admin" />
          {error && <StatusCard type="error" title="Erreur" message={error} />}
          <button type="submit" className="primary-button full" disabled={loading}>
            {loading ? <Loader2 size={17} /> : <ShieldCheck size={17} />}
            Entrer
          </button>
        </form>
      ) : (
        <section className="logs-panel">
          <div className="toolbar">
            <strong>{logs.length} logs</strong>
            <div>
              <button type="button" className="secondary-button" onClick={() => loadLogs(token)} disabled={loading}>
                <RefreshCw size={16} />
                Rafraîchir
              </button>
              <button type="button" className="icon-button" onClick={logout} aria-label="Déconnexion">
                <LogOut size={18} />
              </button>
            </div>
          </div>

          {error && <StatusCard type="error" title="Erreur" message={error} />}

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Type</th>
                  <th>Token</th>
                  <th>Fichier</th>
                  <th>Statut</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td>{new Date(log.created_at).toLocaleString("fr-FR")}</td>
                    <td>{log.event_type}</td>
                    <td>{shortToken(log.token)}</td>
                    <td>{log.filename || "-"}</td>
                    <td>
                      <span className={`badge ${log.success ? "ok" : "fail"}`}>{log.success ? "ok" : "échec"}</span>
                    </td>
                  </tr>
                ))}
                {!logs.length && (
                  <tr>
                    <td colSpan="5" className="empty-cell">
                      Aucun log
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </AnimatedPage>
  );
}
