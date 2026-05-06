import { KeyRound, Link2 } from "lucide-react";

const modes = [
  {
    id: "single_link",
    title: "Lien unique",
    description: "Un seul téléchargement, sans mot de passe.",
    icon: Link2,
  },
  {
    id: "password",
    title: "Mot de passe",
    description: "Déchiffrement avec une clé dérivée du secret.",
    icon: KeyRound,
  },
];

export default function ModeSelector({ mode, onModeChange }) {
  return (
    <div className="mode-grid">
      {modes.map((item) => {
        const Icon = item.icon;
        const selected = mode === item.id;
        return (
          <button
            key={item.id}
            type="button"
            className={`mode-card ${selected ? "selected" : ""}`}
            onClick={() => onModeChange(item.id)}
          >
            <span className="mode-icon">
              <Icon size={20} />
            </span>
            <span>
              <strong>{item.title}</strong>
              <small>{item.description}</small>
            </span>
          </button>
        );
      })}
    </div>
  );
}
