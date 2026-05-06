import { AlertCircle, CheckCircle2, Info, Loader2 } from "lucide-react";

const icons = {
  error: AlertCircle,
  success: CheckCircle2,
  loading: Loader2,
  info: Info,
};

export default function StatusCard({ type = "info", title, message }) {
  const Icon = icons[type] || Info;

  return (
    <div className={`status-card ${type}`}>
      <span className="status-icon">
        <Icon size={21} />
      </span>
      <div>
        {title && <strong>{title}</strong>}
        {message && <p>{message}</p>}
      </div>
    </div>
  );
}
