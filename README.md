# CryptoBox — Encrypted file sharing

CryptoBox is a web app that encrypts a file and generates a temporary link for sharing it, with optional password protection.

## Features

- File uploads through a React interface
- Server-side AES-256-GCM encryption
- Single-use download links
- Password-protected links with PBKDF2 key derivation
- Automatic link expiration after 24 hours
- Secure downloads with error handling
- Event logging
- A password-protected admin page
- A project page explaining how the app works and why we chose these technologies

## Technology stack

- Frontend: React (JavaScript), Vite, lucide-react
- Backend: Python, FastAPI, SQLAlchemy
- Database: SQLite
- Cryptography library: `cryptography`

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

Clone the repository:

```bash
git clone https://github.com/fafifou03/cryptobox.git
cd cryptobox
```

## Run the backend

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

API: `http://localhost:8000`

For a quick health check, open:

```text
http://localhost:8000/api/health
```

## Run the frontend

Open a second terminal at the project root and run:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

On Windows with Command Prompt, run:

```cmd
cd frontend
npm install
copy .env.example .env
npm run dev
```

Web interface: `http://localhost:5173`

The navigation includes:

- Home (Accueil)
- Send (Envoyer)
- Project (Projet)
- Admin

## Environment variables

Backend settings in `backend/.env`:

```env
DATABASE_URL=sqlite:///./cryptobox.db
ADMIN_PASSWORD=change-me-admin-password
SECRET_KEY=change-me-with-a-long-random-secret-key-32-chars-minimum
FRONTEND_URL=http://localhost:5173
MAX_FILE_SIZE_MB=20
TOKEN_EXPIRATION_HOURS=24
STORAGE_DIR=storage
```

Frontend settings in `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000/api
```

Keep actual `.env` files out of version control.

## SQLite and storage

On startup, FastAPI initializes SQLite and creates the `files` and `logs` tables if needed.

- `files` stores the token, original filename, stored filename, mode, nonce, salt, server key when needed, expiration time, and download count.
- `logs` records uploads, downloads, errors, and admin sign-ins.
- The app creates the SQLite database at the location specified by `DATABASE_URL`.
- Encrypted files are stored in `backend/storage`.
- Links stop working when they expire.
- Files are removed from storage when they expire or after a single-use download.

## How encryption works

- **Single-use links.** The server generates a random key and encrypts the file with AES-256-GCM. The link expires and can be used only once.
- **Password-protected links.** The app derives a key from the password using PBKDF2-HMAC-SHA256 and a random salt. Neither the password nor the derived key is stored.
- Each encryption operation uses a new random nonce.

## Backend tests

From the project root, run:

```powershell
cd backend
.\.venv\Scripts\activate
pytest
```

The tests cover:

- Creating the SQLite tables
- Uploading a file in single-use mode
- Uploading a password-protected file
- Downloading via a single-use link without a JSON request body
- Downloading with the correct password
- Rejecting an incorrect password
- Rejecting an expired link
- Rejecting a link that has already been used
- Viewing admin logs

## Security notes

I built CryptoBox as a learning and portfolio project to explore encryption, SQLite persistence, logging, and full-stack file transfers. Production use would require a full security audit.
