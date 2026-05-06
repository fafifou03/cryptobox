import { Check, Clipboard, Link2 } from "lucide-react";
import { useState } from "react";

export default function ShareLinkCard({ result }) {
  const [copied, setCopied] = useState(false);

  async function copyLink() {
    await navigator.clipboard.writeText(result.download_url);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <div className="share-card compact-result">
      <div className="result-head">
        <Check size={18} />
        <strong>Lien prêt</strong>
        <span>Expire dans 24 h</span>
      </div>

      <div className="link-box">
        <Link2 size={18} />
        <input value={result.download_url} readOnly aria-label="Lien de téléchargement" />
        <button type="button" className="primary-button small" onClick={copyLink}>
          <Clipboard size={16} />
          {copied ? "Copié" : "Copier"}
        </button>
      </div>
    </div>
  );
}
