import { FileUp, X } from "lucide-react";
import { useRef, useState } from "react";

function formatSize(bytes) {
  if (!bytes) return "0 o";
  const units = ["o", "Ko", "Mo", "Go"];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  return `${(bytes / 1024 ** index).toFixed(index === 0 ? 0 : 1)} ${units[index]}`;
}

export default function FileDropzone({ file, onFileChange }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);
    const dropped = event.dataTransfer.files?.[0];
    if (dropped) onFileChange(dropped);
  }

  return (
    <div
      className={`dropzone ${dragging ? "dragging" : ""}`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <input
        ref={inputRef}
        type="file"
        className="visually-hidden"
        onChange={(event) => onFileChange(event.target.files?.[0] || null)}
      />

      <div className="dropzone-icon">
        <FileUp size={40} />
      </div>

      {file ? (
        <div className="selected-file">
          <div>
            <strong>{file.name}</strong>
            <span>{formatSize(file.size)}</span>
          </div>
          <button type="button" className="icon-button" onClick={() => onFileChange(null)} aria-label="Retirer le fichier">
            <X size={18} />
          </button>
        </div>
      ) : (
        <>
          <p>Déposez un fichier</p>
          <span>ou choisissez-le sur votre ordinateur</span>
          <button type="button" className="secondary-button" onClick={() => inputRef.current?.click()}>
            Choisir
          </button>
        </>
      )}
    </div>
  );
}
