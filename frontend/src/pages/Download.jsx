import { Download as DownloadIcon, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { downloadEncryptedFile, extractApiError, getDownloadedFilename, getFileInfo } from "../api.js";
import AnimatedPage from "../components/AnimatedPage.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusCard from "../components/StatusCard.jsx";

export default function Download() {
  const { token } = useParams();
  const [info, setInfo] = useState(null);
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    let active = true;

    async function loadInfo() {
      setLoading(true);
      setError("");
      try {
        const data = await getFileInfo(token);
        if (active) setInfo(data);
      } catch (apiError) {
        if (active) setError(await extractApiError(apiError));
      } finally {
        if (active) setLoading(false);
      }
    }

    loadInfo();
    return () => {
      active = false;
    };
  }, [token]);

  async function handleDownload(event) {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (info?.requires_password && !password.trim()) {
      setError("Mot de passe requis.");
      return;
    }

    setDownloading(true);
    try {
      const response = await downloadEncryptedFile(token, password.trim());
      const filename = getDownloadedFilename(response, info?.original_filename);
      const url = URL.createObjectURL(response.data);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      setSuccess("Téléchargement lancé.");
      if (info?.mode === "single_link") {
        setInfo((current) => ({
          ...current,
          available: false,
          message: "Ce lien a déjà été utilisé.",
        }));
      }
    } catch (apiError) {
      setError(await extractApiError(apiError));
    } finally {
      setDownloading(false);
    }
  }

  return (
    <AnimatedPage className="work-page download-page">
      <section className="page-head">
        <span className="kicker">Télécharger</span>
        <h1>Récupérer un fichier</h1>
      </section>

      {loading && <StatusCard type="loading" title="Vérification" message="Recherche du fichier." />}
      {!loading && error && !info && <StatusCard type="error" title="Lien indisponible" message={error} />}

      {!loading && info && (
        <form className="transfer-panel" onSubmit={handleDownload}>
          <div className="file-summary">
            <span>Fichier</span>
            <strong>{info.original_filename}</strong>
            <small>Expire le {new Date(info.expires_at).toLocaleString("fr-FR")}</small>
          </div>

          {!info.available && <StatusCard type="error" title="Indisponible" message={info.message || "Ce fichier n'est plus disponible."} />}
          {info.available && info.requires_password && <PasswordInput value={password} onChange={setPassword} />}
          {error && <StatusCard type="error" title="Erreur" message={error} />}
          {success && <StatusCard type="success" title="OK" message={success} />}

          {info.available && (
            <button type="submit" className="primary-button full" disabled={downloading}>
              {downloading ? <Loader2 size={17} /> : <DownloadIcon size={17} />}
              Télécharger
            </button>
          )}
        </form>
      )}
    </AnimatedPage>
  );
}
