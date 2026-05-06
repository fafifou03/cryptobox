import { Database, KeyRound, LockKeyhole, Timer } from "lucide-react";

import AnimatedPage from "../components/AnimatedPage.jsx";

const points = [
  {
    icon: LockKeyhole,
    title: "Chiffrement",
    text: "AES-256-GCM avant stockage.",
  },
  {
    icon: Timer,
    title: "Expiration",
    text: "Liens valables 24 heures.",
  },
  {
    icon: KeyRound,
    title: "Accès",
    text: "Lien unique ou mot de passe.",
  },
  {
    icon: Database,
    title: "Suivi",
    text: "Métadonnées et logs en SQLite.",
  },
];

export default function Projet() {
  return (
    <AnimatedPage className="work-page about-page">
      <section className="page-head">
        <span className="kicker">Projet</span>
        <h1>CryptoBox</h1>
        <p>
          Une application web de transfert de fichiers chiffrés, construite avec React, FastAPI et SQLite.
        </p>
      </section>

      <section className="about-grid">
        {points.map((item) => {
          const Icon = item.icon;
          return (
            <article key={item.title}>
              <Icon size={20} />
              <strong>{item.title}</strong>
              <p>{item.text}</p>
            </article>
          );
        })}
      </section>

      <p className="stack-line">React · FastAPI · SQLite · AES-256-GCM · PBKDF2</p>
    </AnimatedPage>
  );
}
