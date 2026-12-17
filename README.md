<div align="center">

# 🎡 A1 Lucky Spin

### A customer prize-wheel lottery for **A1 Home Appliances**

Customers enter their details and invoice number, spin a physics-based prize wheel,
and see what they won — while the store manages everything from a built-in admin panel.

![Version](https://img.shields.io/badge/version-1.6.1-E8B85A?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/android-WebView%20%2B%20Kivy-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Database](https://img.shields.io/badge/sqlite-local-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![UI](https://img.shields.io/badge/UI-Persian%20%7C%20RTL-8B5CF6?style=for-the-badge)

</div>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [What's New in 1.6.1](#-whats-new-in-155)
- [Features](#-features)
- [How It Works](#-how-it-works)
- [Quick Start (Desktop)](#-quick-start-desktop)
- [Building the Android APK](#-building-the-android-apk)
- [Admin Panel Guide](#-admin-panel-guide)
- [Project Structure](#-project-structure)
- [Architecture](#-architecture)
- [Database Schema](#-database-schema)
- [RPC API Reference](#-rpc-api-reference)
- [Configuration](#-configuration)
- [Security](#-security)
- [Troubleshooting](#-troubleshooting)
- [Known Limitations](#-known-limitations)
- [Credits](#-credits)

---

## 🌟 Overview

**A1 Lucky Spin** is an offline, single-device lottery kiosk. A cashier (or the customer) enters the
customer's name, phone number, purchase section and invoice number. The customer then spins an
animated wheel with realistic physics and instantly learns the result.

Everything runs locally: no server, no internet connection and no accounts are required. Results are
stored in a local SQLite database, and a password-protected admin panel lets the store manage
customers, prizes and even the exact layout of the wheel.

The interface is fully **Persian (RTL)** and designed for tablets and phones.

---

## 🆕 What's New in 1.6.1

| | Change |
| --- | --- |
| 🧩 **Wheel layout editor** | Rearrange prize sectors on a live wheel preview with your finger (drag & drop or tap-tap swap). Customers see the wheel in exactly that order. |
| 💾 **Persistent wheel order** | The wheel order is saved and survives restarts. Adding, removing or renaming prizes keeps the rest of the layout intact. |
| 🐛 **Admin saves fixed** | A failed write could leave the database locked, silently blocking later changes. All writes now roll back automatically, and WAL mode prevents lock conflicts. |
| 🖼️ **Stale wheel fixed** | The wheel picture now always redraws when prizes change, so the image always matches the real draw. |

---

## ✨ Features

### 🎰 Customer Experience
- **Physics-based wheel** drawn on a canvas, with friction, pegs and a pointer that flicks as it passes each peg
- **Fair draws**: uses a cryptographically secure random generator (`SystemRandom`)
- **One play per invoice**, enforced in the database (the result is saved *before* the animation starts, so closing the app mid-spin can't be used to cheat)
- **Purchase section** selection (furniture, bedding, carpets, appliances, china & crystal, digital, chandeliers, curtains) so the store knows where the sale came from
- **Smart phone validation** – accepts Persian/Arabic digits and formats like `0912…`, `912…`, `98912…`, `0098912…`
- Celebration screen with confetti for winners, friendly message for everyone else

### 🛠️ Admin Panel
- **First-run setup**: the first admin account is created on the device itself
- **Dashboard** with live statistics: registered, played, pending, wins and success rate
- **Prize breakdown** chart showing how many times each prize has been won
- **Customer management**: search, pagination, add, edit and delete
- **Prize management**: add, edit, delete prizes, set quantities and colors
- **🧩 Wheel layout editor**: drag sectors around a live preview of the wheel
- Brute-force protection: 5 failed logins lock the panel for 5 minutes

### 📱 Platform
- Runs on **Android** (full-screen WebView hosted by Kivy) and on **desktop** (browser preview)
- **No external Python dependencies** on desktop
- Works fully **offline**

---

## 🧭 How It Works

```
 ┌────────────┐     ┌────────────┐     ┌────────────┐
 │   Login    │ ──► │   Wheel    │ ──► │   Result   │
 │  (details) │     │   (spin)   │     │  (prize)   │
 └─────┬──────┘     └────────────┘     └─────┬──────┘
       │ ⋮ menu                              │
       ▼                                     ▼
 ┌────────────┐                        Play again with
 │   Admin    │                         new invoice
 │   Panel    │
 └────────────┘
```

1. **Register** – name, phone, purchase section and invoice number are validated and stored.
2. **Spin** – the backend picks a random sector, saves the result and returns the index.
3. **Animate** – the web UI spins the wheel so that it lands exactly on the chosen sector.
4. **Result** – winners are asked to contact the A1 team to claim their prize.

---

## 🚀 Quick Start (Desktop)

Desktop mode needs **only Python 3.8+** – no packages to install.

```bash
git clone https://github.com/CAgent47/Lottery.git
cd Lottery
python3 main.py
```

The app starts a local server and opens your browser at:

```
http://0.0.0.0:8765/
```

> 💡 Use `http://127.0.0.1:8765/` in the browser if `0.0.0.0` doesn't open on your system.
> The database file `lottery.db` is created next to the project on first run.

### First launch checklist

1. Tap the **⋮ menu** on the login screen and open **Admin**.
2. Create your admin username (4+ characters) and password (8+ characters).
3. Review the prizes and the wheel layout.
4. Go back and try a test spin with a sample invoice.

---

## 📦 Building the Android APK

On Android, the app is a Kivy shell that hosts a full-screen **WebView**. Pages are loaded from
`file://`, so no local HTTP server or cleartext traffic is needed.

### Requirements

- Linux or WSL
- [Buildozer](https://github.com/kivy/buildozer)

```bash
pip install buildozer
buildozer init
```

### Recommended `buildozer.spec` values

```ini
[app]
title = A1 Lucky Spin
package.name = a1luckyspin
package.domain = com.a1
source.dir = .
source.include_exts = py,png,jpg,ttf,html,css,js,svg,woff2,woff
source.exclude_dirs = bin, .buildozer, __pycache__, .git
source.exclude_patterns = *.bak, *.log, lottery.db, *.db
version = 1.6.1

# --- Branding (EIVAN / A1) ---
icon.filename = %(source.dir)s/assets/brand/icon.png
icon.adaptive_foreground.filename = %(source.dir)s/assets/brand/icon-foreground.png
icon.adaptive_background.filename = %(source.dir)s/assets/brand/icon-background.png
presplash.filename = %(source.dir)s/assets/brand/presplash.png
presplash.color = #0B0D12

requirements = python3,kivy==2.3.0,pyjnius,android,sqlite3

orientation = all
fullscreen = 1
android.permissions = INTERNET,READ_EXTERNAL_STORAGE
android.archs = arm64-v8a, armeabi-v7a

android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.logcat_filters = *:S python:D

p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1

```

### Build

```bash
buildozer -v android debug
```

The APK appears in `bin/`. It is signed with a debug key, which is fine for installing on your own devices.

### Notes

- The database lives in the app's **`user_data_dir`**, so customer data survives app updates.
- If installation reports a *corrupt package* on old devices, make sure the APK is signed and that
  the architecture matches the device (`armeabi-v7a` for 32-bit systems).
- After changing any file inside `web/`, rebuild the APK – web files are bundled inside it.

---

## 🔐 Admin Panel Guide

Open it from the **⋮ menu** on the login screen.

### Dashboard
Statistics (wins, played, pending, success rate), prize breakdown and the customer table with
search and pagination.

### Customers
| Action | Description |
| --- | --- |
| **Add** | Create a customer manually, optionally with a finished result |
| **Edit** | Change name, phone, purchase section, played status and prize |
| **Delete** | Remove a customer and free the invoice number |
| **Search** | By name, phone, invoice number or purchase section |

### Prizes
- Each prize has a **name**, **quantity** (number of sectors) and **color**.
- **Pooch** (the "no prize" sector) is reserved: it can't be deleted or renamed, but its quantity and
  its two alternating colors can be changed.
- **Rule:** no prize may occupy more than half of all sectors; otherwise the wheel can't be arranged
  without identical sectors touching. The panel blocks changes that would break this rule.

### 🧩 Wheel Layout Editor
A live preview of the wheel sits at the bottom of the panel.

- **Drag** a sector onto another to swap them, or **tap** one and then tap the other.
- The **red marker** at the top shows where the real pointer sits.
- Neighboring identical prizes are outlined in **red** as a warning (saving is still allowed).
- **Save** applies the order to the customer wheel, **Shuffle** generates a fresh random arrangement,
  and **Revert** discards unsaved changes.

---

## 📂 Project Structure

```
Lottery/
├── main.py              # Entry point: Android shell or desktop dev server
├── shell.py             # Android: Kivy app that hosts the WebView
├── webbridge.py         # Android: WebView + hash-based RPC bridge
├── dev_server.py        # Desktop: local HTTP server + /api endpoint
├── backend.py           # All application logic (RPC methods)
│
├── core/
│   ├── config.py        # App title, DB file name, paths, reserved prize name
│   ├── database.py      # SQLite layer: schema, migrations, wheel items
│   ├── wheel.py         # Default prizes + no-adjacent-duplicates arrangement
│   └── utils.py         # Digit conversion and phone normalization
│
├── dbmanagement/
│   ├── dbconnect.py     # Short-lived SQLite connections for admin queries
│   └── queries.py       # Stats, search/pagination, user create/edit/delete
│
├── purchase/
│   └── column.py        # Purchase sections (single source of truth)
│
└── web/
    ├── index.html       # UI markup
    ├── style.css        # Dark, gold-accented RTL styling
    └── app.js           # UI logic, wheel drawing, spin physics, admin panel
```

---

## 🏗️ Architecture

The UI is plain **HTML / CSS / JavaScript**. The same `Backend` class serves both platforms through a
tiny RPC layer: `backend.handle(method, params) → dict`.

```
        ┌────────────────────────── web/app.js ───────────────────────────┐
        │                                                                 │
   Android (file://)                                              Desktop (http://)
   location.hash = "rpc/<id>/<base64url(json)>"                  fetch("/api", POST)
        │                                                                 │
        ▼                                                                 ▼
   webbridge.py polls WebView URL                                  dev_server.py
   → backend.handle() →                                            → backend.handle() →
   evaluateJavascript("__rpcReply(...)")                           JSON response
        └───────────────────────────────┬─────────────────────────────────┘
                                        ▼
                                   backend.py
                                        │
                          ┌─────────────┴─────────────┐
                          ▼                           ▼
                  core/database.py            dbmanagement/queries.py
                          └─────────────┬─────────────┘
                                        ▼
                                  SQLite (WAL)
```

**Design notes**

- All RPC calls are serialized with a lock; every database write is wrapped in a transaction that
  commits on success and rolls back on any error.
- The wheel is cached in memory and rebuilt after every admin change.
- The wheel order is stored in the database so it stays stable across restarts.

---

## 🗄️ Database Schema

SQLite file: `lottery.db` (desktop: next to the project · Android: app `user_data_dir`).

### `lottery` – customers and results
| Column | Type | Description |
| --- | --- | --- |
| `factorID` | INTEGER, PK | Invoice number |
| `username` | TEXT | Full name |
| `first_name` / `last_name` | TEXT | Name parts |
| `phone` | TEXT | Normalized `09XXXXXXXXX` |
| `purchase_section` | TEXT | Where the customer bought |
| `lottery_check` | INTEGER | `0` = not played, `1` = played |
| `prize` | TEXT | Result (default: the *pooch* sentinel) |
| `played_at` | TEXT | Local timestamp of the spin |

### `wheel_items` – prizes
| Column | Type | Description |
| --- | --- | --- |
| `id` | INTEGER, PK | |
| `name` | TEXT, UNIQUE | Prize name |
| `count` | INTEGER | Number of sectors |
| `color` / `color2` | TEXT | `#RRGGBB` (`color2` only used by pooch) |
| `is_pooch` | INTEGER | `1` for the reserved "no prize" row |
| `sort_order` | INTEGER | Display order in the admin list |

### `admin_config` – settings
Key/value store used for the admin username, the password hash and the saved wheel layout
(`wheel_layout`).

> The database migrates itself on startup: missing columns are added and legacy constraints are rebuilt.

### Useful queries

```bash
# All winners
sqlite3 lottery.db "SELECT factorID, first_name, last_name, phone, prize, played_at
                    FROM lottery WHERE lottery_check = 1 AND prize != 'پوچ';"

# Current prizes
sqlite3 lottery.db "SELECT name, count, is_pooch FROM wheel_items;"
```

---

## 🔌 RPC API Reference

All methods take a JSON object and return `{"ok": true, ...}` or `{"ok": false, "error": "..."}`.
Admin methods require a session `token` obtained from `admin_login`.

| Method | Auth | Purpose |
| --- | :---: | --- |
| `config` | – | Wheel sectors, colors and purchase sections |
| `register` | – | Validate and register a customer + invoice |
| `spin` | – | Draw a prize and mark the invoice as played |
| `exit` | – | Close the app (Android) |
| `admin_status` | – | Whether an admin has been set up |
| `admin_setup` | – | Create the first admin account |
| `admin_login` / `admin_logout` | – / ✔ | Start / end an admin session |
| `admin_dashboard` | ✔ | Stats, prize breakdown, paginated customers |
| `admin_create_user` / `admin_update_user` / `admin_delete_user` | ✔ | Customer management |
| `admin_list_wheel` | ✔ | Prizes, layout and colors |
| `admin_create_wheel_item` / `admin_update_wheel_item` / `admin_delete_wheel_item` | ✔ | Prize management |
| `admin_save_layout` | ✔ | Save a custom sector order |
| `admin_shuffle_wheel` | ✔ | Generate a new random arrangement |

---

## ⚙️ Configuration

| What | Where |
| --- | --- |
| App title, DB file name, reserved prize name | `core/config.py` |
| Default prizes (first run only) | `core/wheel.py` → `DEFAULT_WHEEL_ITEMS` |
| Purchase sections | `purchase/column.py` → `SECTIONS` |
| Colors and styling | `web/style.css` (CSS variables in `:root`) |
| Desktop port | `dev_server.py` → `PORT` |
| Login lockout (attempts / duration) | `backend.py` → `_record_failed_attempt` |

> Default prizes are only used when the `wheel_items` table is empty. After that, the admin panel is
> the source of truth.

---

## 🛡️ Security

- Admin passwords are hashed with **PBKDF2-HMAC-SHA256** (100,000 iterations, random salt).
- Session tokens are random 256-bit values kept **in memory** only.
- **5 failed logins** lock the admin login for **5 minutes**.
- Input is validated and length-limited on the backend; SQL uses parameterized queries.
- Draws use `random.SystemRandom`.

---

## 🧰 Troubleshooting

| Problem | Solution |
| --- | --- |
| *App not installed – package appears to be corrupt* | Sign the APK (debug key is fine) and match the device architecture |
| *Failed to extract private data* on launch | Free up storage, uninstall the old version, reinstall; build with `armeabi-v7a` for 32-bit systems |
| Changes in the admin panel don't show on the wheel | Make sure you're running the latest version and the same database file (desktop vs. phone use different files) |
| `database is locked` | Fixed in 1.5.5 – update `core/database.py` and `backend.py` |
| Can't type in fields on Linux desktop (Kivy builds) | Disable the problematic mouse provider: `Config.set('input', 'mouse', 'mouse,disable_multitouch')` |
| Allow a test invoice to be played again | `UPDATE lottery SET lottery_check = 0 WHERE factorID = <id>;` |

---

## ⚠️ Known Limitations

- **Invoice numbers are not verified** against a sales system; any positive number is accepted.
- Data is **local to each device**; there is no synchronization between devices.
- Admin sessions are kept in memory, so restarting the app signs the admin out.
- The desktop preview server listens on all interfaces (`0.0.0.0`) – run it only on trusted networks.
- Phone validation targets Iranian mobile numbers (`09XXXXXXXXX`).

---

## 🗺️ Roadmap Ideas

- Export results to Excel / CSV
- Optional invoice verification against the store's sales database
- Multi-branch sync
- Prize stock tracking

---

## 👤 Credits

**Developer:** [CAgent_47](https://github.com/CAgent47) and [Vesper](https://github.com/dev-vesper)

**Built for:** A1 Home Appliances

---

<div align="center">

Made with ❤️ and a lot of spinning 🎡

</div>

## 📄 License

This is proprietary software created for A1 Home Appliances. All rights reserved.
Contact the owner for permission to use or redistribute it.
