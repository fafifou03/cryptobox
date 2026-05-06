import { ArrowRight, UploadCloud } from "lucide-react";
import { Link } from "react-router-dom";

import AnimatedPage from "../components/AnimatedPage.jsx";

export default function Home() {
  return (
    <AnimatedPage className="home-page">
      <section className="home-hero">
        <div className="home-copy">
          <span className="kicker">Fichier chiffré · lien temporaire</span>
          <h1>Transfert de fichiers chiffrés</h1>
          <p>
            CryptoBox chiffre un fichier, génère un lien valable 24 heures et permet de choisir entre lien unique ou mot de passe.
          </p>

          <div className="home-actions">
            <Link className="primary-button" to="/upload">
              <UploadCloud size={17} />
              Envoyer
            </Link>
            <Link className="secondary-button" to="/projet">
              Le projet
              <ArrowRight size={16} />
            </Link>
          </div>
        </div>

        <div className="hero-visual" aria-hidden="true">
          <img src="/hero-visual.jpg" alt="" />
        </div>
      </section>
    </AnimatedPage>
  );
}
