# CryptoBox — Transfert de fichiers chiffré

CryptoBox est une application web permettant de chiffrer un fichier, de générer un lien temporaire et de le partager avec ou sans mot de passe.

## Fonctionnalités

- Upload de fichier depuis une interface React
- Chiffrement AES-256-GCM côté backend
- Mode lien unique, utilisable une seule fois
- Mode lien + mot de passe, avec clé dérivée par PBKDF2
- Expiration automatique des liens après 24 h
- Téléchargement sécurisé avec gestion des erreurs
- Journalisation des événements importants
- Page admin protégée par mot de passe
- Page Projet expliquant le fonctionnement et les choix techniques

## Stack

- Frontend : React JavaScript, Vite, lucide-react
- Backend : Python, FastAPI, SQLAlchemy
- Base de données : SQLite
- Cryptographie : `cryptography`

## Architecture

```text
cryptobox/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── config.py
│   │   ├── routes/
│   │   ├── services/
│   │   └── utils/
│   ├── storage/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── styles/
│   ├── package.json
│   └── .env.example
└── README.md
```

## Installation

Clonez le projet :

```bash
git clone https://github.com/fafifou03/cryptobox.git
cd cryptobox
```

## Lancer le backend

### Windows

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

### macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

API : `http://localhost:8000`

Test rapide :

```text
http://localhost:8000/api/health
```

## Lancer le frontend

Dans un deuxième terminal, depuis la racine du projet :

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Sur Windows avec `cmd`, utilisez plutôt :

```cmd
cd frontend
npm install
copy .env.example .env
npm run dev
```

Interface : `http://localhost:5173`

Navigation :

- Accueil
- Envoyer
- Projet
- Admin

## Variables d'environnement

Backend, dans `backend/.env` :

```env
DATABASE_URL=sqlite:///./cryptobox.db
ADMIN_PASSWORD=change-me-admin-password
SECRET_KEY=change-me-with-a-long-random-secret-key-32-chars-minimum
FRONTEND_URL=http://localhost:5173
MAX_FILE_SIZE_MB=20
TOKEN_EXPIRATION_HOURS=24
STORAGE_DIR=storage
```

Frontend, dans `frontend/.env` :

```env
VITE_API_URL=http://localhost:8000/api
```

Les fichiers `.env` réels ne doivent pas être versionnés.

## SQLite et persistance

Au démarrage, FastAPI initialise automatiquement SQLite et crée les tables `files` et `logs` si elles n'existent pas.

- `files` contient les métadonnées des fichiers : token, nom original, nom stocké, mode, nonce, salt, clé serveur si nécessaire, expiration, compteur de téléchargements.
- `logs` contient les événements : upload, téléchargement, erreurs, connexions admin.
- Le fichier SQLite est créé depuis `DATABASE_URL`.
- Les fichiers chiffrés sont stockés dans `backend/storage`.
- Les liens expirés sont rendus indisponibles.
- Les fichiers expirés ou utilisés en mode lien unique sont supprimés du stockage.

## Fonctionnement crypto

- Mode lien unique : une clé aléatoire serveur chiffre le fichier avec AES-256-GCM. Le lien expire et ne peut servir qu'une fois.
- Mode mot de passe : la clé est dérivée du mot de passe avec PBKDF2-HMAC-SHA256 et un salt aléatoire. Le mot de passe et la clé dérivée ne sont pas stockés.
- Un nonce aléatoire est généré pour chaque chiffrement.

## Tests backend

Depuis la racine du projet :

```powershell
cd backend
.\.venv\Scripts\activate
pytest
```

Les tests couvrent :

- création des tables SQLite
- upload en mode lien unique
- upload en mode mot de passe
- téléchargement sans body JSON pour le mode lien unique
- téléchargement avec bon mot de passe
- échec avec mauvais mot de passe
- échec lien expiré
- échec lien déjà utilisé
- consultation des logs admin

## Notes de sécurité

CryptoBox est un projet pédagogique et portfolio. Il illustre des notions de chiffrement, de persistance SQLite, de logs et de flux full-stack. Pour un usage production, un audit de sécurité complet serait nécessaire.
