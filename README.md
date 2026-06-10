# SnapURL — URL Shortener with Analytics

A full stack URL shortener built with **Python Flask**, **SQLite**, **HTML/CSS**, and **JavaScript**.
Shorten long URLs, track clicks, view analytics, and search your links.

---

## Features

- Shorten any URL instantly with a 6-character code
- Custom short codes (e.g. `localhost:5000/mylink`)
- Click tracking — every visit is logged
- Analytics dashboard — daily click chart (last 7 days)
- Per-link analytics with mini chart
- Live search — filter links by name or URL
- Copy to clipboard with one click
- Delete links
- 404 page for invalid short codes
- Fully responsive (mobile friendly)

---

## Tech Stack

| Layer    | Technology              |
|----------|-------------------------|
| Backend  | Python, Flask           |
| Database | SQLite (2 tables)       |
| Frontend | HTML, CSS, JavaScript   |
| Charts   | Chart.js                |

---

## How It Works

1. User pastes a long URL → Flask generates a 6-char MD5 hash code
2. Code + URL saved to `urls` table in SQLite
3. Visiting `/abc123` → Flask looks up the code → redirects (HTTP 302) to original URL
4. Every redirect increments the click counter (SQL UPDATE) and logs to `clicks` table
5. Analytics page reads from both tables using JOIN queries

---

## How to Run (VS Code)

### Step 1 — Open folder in VS Code
```
File → Open Folder → select the url-shortener folder
```

### Step 2 — Open terminal
```
Terminal → New Terminal
```

### Step 3 — Install Flask
```bash
pip install flask
```

### Step 4 — Run the app
```bash
python app.py
```

### Step 5 — Open browser
```
http://127.0.0.1:5000
```

The database (`urls.db`) is created automatically on first run.

---

## Project Structure

```
url-shortener/
├── app.py                  ← Flask backend (all routes + DB logic)
├── requirements.txt        ← Python dependencies
├── README.md
├── .gitignore
├── templates/
│   ├── index.html          ← Main dashboard
│   └── 404.html            ← Not found page
└── static/
    └── style.css           ← All styling
```

---

## Database Design

### urls table
| Column     | Type    | Description                        |
|------------|---------|------------------------------------|
| id         | INTEGER | Primary key, auto-increment        |
| original   | TEXT    | The full original URL              |
| short_code | TEXT    | Unique 6-char code                 |
| title      | TEXT    | Optional label                     |
| created_at | TEXT    | Timestamp of creation              |
| clicks     | INTEGER | Total click count                  |

### clicks table
| Column     | Type    | Description                        |
|------------|---------|------------------------------------|
| id         | INTEGER | Primary key, auto-increment        |
| url_id     | INTEGER | Foreign key → urls.id              |
| clicked_at | TEXT    | Timestamp of each click            |

---

## Resume Bullet Points (copy these!)

- Built a full stack URL Shortener using Python Flask and SQLite with MD5-based short code generation and collision handling
- Implemented HTTP 302 redirect routing and click analytics using a two-table relational database with foreign key constraint
- Added per-link analytics API endpoint (`/api/stats/<id>`) returning JSON data consumed by Chart.js for dynamic chart rendering
- Built live client-side search using JavaScript to filter links without page reload
- Designed a responsive dashboard with summary stats, 7-day click trend chart, and per-link mini analytics panel
