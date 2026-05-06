import { Loader2, Send } from "lucide-react";
import { useState } from "react";

import { extractApiError, uploadEncryptedFile } from "../api.js";
import AnimatedPage from "../components/AnimatedPage.jsx";
import FileDropzone from "../components/FileDropzone.jsx";
import ModeSelector from "../components/ModeSelector.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import ShareLinkCard from "../components/ShareLinkCard.jsx";
import StatusCard from "../components/StatusCard.jsx";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [mode, setMode] = useState("single_link");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setResult(null);

    if (!file) {
      setError("Choisissez un fichier.");
      return;
    }

    if (mode === "password" && !password.trim()) {
      setError("Ajoutez un mot de passe.");
      return;
    }

    setLoading(true);
    try {
      const payload = await uploadEncryptedFile({ file, mode, password: password.trim() });
      setResult(payload);
      setFile(null);
      setPassword("");
    } catch (apiError) {
      setError(await extractApiError(apiError));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AnimatedPage className="work-page">
      <section className="page-head">
        <span className="kicker">Transférer</span>
        <h1>Envoyer un fichier</h1>
        <p>Un fichier. Un mode. Un lien valable 24 heures.</p>
      </section>

      <form className="transfer-panel" onSubmit={handleSubmit}>
        <FileDropzone file={file} onFileChange={setFile} />
        <ModeSelector mode={mode} onModeChange={setMode} />

        {mode === "password" && <PasswordInput value={password} onChange={setPassword} />}

        {error && <StatusCard type="error" title="Erreur" message={error} />}
        {loading && <StatusCard type="loading" title="Chiffrement" message="Création du lien en cours." />}

        <button type="submit" className="primary-button full" disabled={loading}>
          {loading ? <Loader2 size={17} /> : <Send size={17} />}
          Générer le lien
        </button>
      </form>

      {result && <ShareLinkCard result={result} />}
    </AnimatedPage>
  );
}
