import { ShieldCheck } from "lucide-react";
import { NavLink } from "react-router-dom";

const links = [
  { to: "/", label: "Accueil" },
  { to: "/upload", label: "Envoyer" },
  { to: "/projet", label: "Projet" },
  { to: "/admin", label: "Admin" },
];

export default function Navbar() {
  return (
    <header className="navbar">
      <NavLink to="/" className="brand" aria-label="Accueil CryptoBox">
        <ShieldCheck size={17} />
        <span>CryptoBox</span>
      </NavLink>

      <nav className="nav-links" aria-label="Navigation principale">
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} className={({ isActive }) => (isActive ? "active" : "")}>
            {link.label}
          </NavLink>
        ))}
      </nav>
    </header>
  );
}
