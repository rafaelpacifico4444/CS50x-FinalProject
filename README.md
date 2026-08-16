# Fix iT — CS50x Final Project

**Fix iT** is a personal productivity web app built with Flask and SQLite. It brings together four tools in one place: a calendar, a goals tracker, a quick-notes panel, and a zero-knowledge password manager — the "Safe".

---

## Features

| Module | What it does |
|---|---|
| 📅 Calendar | Add dated events, pin the important ones to the top |
| 🎯 Goals | Create and edit titled goals with descriptions |
| 📌 To Remember | Quick sticky-note style reminders |
| 🔒 Password Manager | Store passwords encrypted — only you can read them |

---

## Password Manager — How It Works

The password manager (called **Safe** internally) is the most security-sensitive part of the project. It was designed so that **even if someone steals the database file, they cannot read any stored password**. Here is how that is achieved.

### The core idea: zero-knowledge encryption

When you unlock the Safe, your master password never gets saved anywhere. Instead, it is used to mathematically derive a secret key on the spot. That key lives only in your server session while the vault is open, and disappears the moment you lock it or log out. The database only ever stores ciphertext — encrypted bytes that are meaningless without the key.

### Step-by-step key derivation

```
your master password  +  kdf_salt (random, stored per user)
           │
           ▼  PBKDF2-HMAC-SHA256  (100,000 iterations — slow on purpose)
       master_key  (32 bytes — never saved)
           │
           ├──▶  HKDF(info="auth")    ──▶  auth_hash  ──▶  saved in DB
           │                                              (only used to verify unlock)
           └──▶  HKDF(info="encrypt") ──▶  encryption_key
                                           (stored in server session only,
                                            gone when vault locks)
```

Two separate keys are derived from the same master password:
- **auth_key** — used only to verify that the password is correct. Its SHA-256 hash is saved in the database.
- **encryption_key** — used to encrypt and decrypt your passwords. It is **never written to disk**.

This separation means that even if the auth hash leaks, it cannot be used to decrypt anything.

### Encryption algorithm

Each password is encrypted with **Fernet** (from the `cryptography` library), which combines AES-128-CBC with an HMAC-SHA256 authentication tag. This means:
- The ciphertext is confidential (no one can read it without the key).
- The ciphertext is authenticated (tampering is detected).
- Each encryption uses a random IV, so encrypting the same password twice produces different ciphertext.

### Auto-lock

The Safe automatically locks after **15 minutes of inactivity**. After that, the encryption key is wiped from the session and you need to enter your master password again to see any passwords — even if you are still logged in.

### What the database actually stores

```
safe table:
  safe_id    → row identifier
  user_id    → which account owns this entry
  label      → the name you gave it (e.g. "GitHub") — stored in plain text
  ciphertext → the password, encrypted — unreadable without the key

users table (added columns):
  kdf_salt       → random bytes used in key derivation (not secret, just unique)
  kdf_auth_hash  → SHA-256 of the auth_key (used to verify unlock)
```

The actual password is never stored. Only encrypted bytes.

### What this protects against

| Threat | Protected? |
|---|---|
| Someone steals the `.db` file | ✅ Yes — ciphertext is useless without the key |
| Someone reads server memory after you log out | ✅ Yes — key is wiped on logout and lock |
| Brute-forcing the master password offline | ✅ Harder — PBKDF2 with 100k iterations slows attackers |
| Server is compromised while vault is open | ⚠️ No — the key is in memory during active use |

The last point is a fundamental limitation of any server-side encryption approach. Full zero-knowledge (where decryption happens in the browser via WebCrypto) would require significant JavaScript on the client and is outside the scope of this project.

---

## Setup

### Requirements

- Python 3.10+
- The packages listed in `requirements.txt`

```bash
pip install -r requirements.txt
```

### Database

If setting up from scratch, run the following in `sqlite3 data.db`:

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    user_name NUMERIC NOT NULL UNIQUE,
    hash TEXT NOT NULL,
    kdf_salt BLOB,
    kdf_auth_hash BLOB
);

CREATE INDEX index_users_name ON users (user_name);

CREATE TABLE safe (
    safe_id    INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    user_id    INTEGER NOT NULL,
    label      TEXT NOT NULL,
    ciphertext BLOB NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE calendar (
    user_id INTEGER,
    pin_id  INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    date    DATE NOT NULL,
    content NOT NULL,
    pined   BOOLEAN NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_user_id ON calendar(user_id);

CREATE TABLE goals (
    user_id  INTEGER,
    goals_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    title    TEXT NOT NULL,
    content  TEXT NOT NULL,
    done     BOOLEAN NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE remember (
    user_id     INTEGER,
    remember_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    content     TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

If upgrading an existing database that already has an older `safe` table:

```sql
DROP TABLE safe;
-- then run the CREATE TABLE safe above

ALTER TABLE users ADD COLUMN kdf_salt BLOB;
ALTER TABLE users ADD COLUMN kdf_auth_hash BLOB;
```

### Running

```bash
python app.py
```

The app starts at `http://127.0.0.1:5000`.

---

## Project Structure

```
project/
├── app.py                      # App factory, Flask-Session config
├── routes.py                   # All routes (calendar, goals, remember, safe)
├── data.db                     # SQLite database (not committed)
├── requirements.txt
├── static/
│   ├── styles.css
│   ├── script.js               # Includes vault reveal/hide logic
│   └── ...images
├── templates/
│   ├── layout.html
│   ├── index.html              # Main dashboard (all four modules)
│   ├── calendar.html
│   ├── login.html
│   ├── register.html
│   └── error.html
└── databasetxt.example/        # SQL schema reference files
```

---

## Password Requirements

When registering, passwords must:
- Be at least 8 characters
- Contain at least one uppercase letter
- Contain at least one number
- Contain at least one symbol
- Not contain dangerous characters (`< > " ' & ; \ #`)

---

## Tech Stack

- **Backend:** Python, Flask, Flask-Session
- **Database:** SQLite via cs50's SQL wrapper
- **Encryption:** `cryptography` (Fernet / HKDF), `hashlib` (PBKDF2, SHA-256), `hmac`
- **Auth:** Werkzeug password hashing
- **Frontend:** Jinja2 templates, Bootstrap 5, vanilla CSS and JS

---

## Built for

CS50x — Harvard's Introduction to Computer Science  
Final Project submission
