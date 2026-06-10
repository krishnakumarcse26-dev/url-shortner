from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import hashlib
import string
import random
from datetime import datetime

app = Flask(__name__)
DB_PATH = 'urls.db'

# ── Database ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS urls (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            original    TEXT NOT NULL,
            short_code  TEXT NOT NULL UNIQUE,
            title       TEXT,
            created_at  TEXT NOT NULL,
            clicks      INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS clicks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            url_id      INTEGER NOT NULL,
            clicked_at  TEXT NOT NULL,
            FOREIGN KEY (url_id) REFERENCES urls(id)
        );
    ''')
    conn.commit()
    conn.close()

# ── Short code generation ─────────────────────────────────
def generate_short_code(original_url, length=6):
    """Generate a unique 6-char short code using hashing + collision handling."""
    chars = string.ascii_letters + string.digits
    # Hash the URL for determinism
    hash_bytes = hashlib.md5(original_url.encode()).hexdigest()
    code = hash_bytes[:length]

    conn = get_db()
    # Collision handling: if code exists, generate a random one
    while conn.execute('SELECT id FROM urls WHERE short_code=?', (code,)).fetchone():
        code = ''.join(random.choices(chars, k=length))
    conn.close()
    return code

# ── Routes ────────────────────────────────────────────────
@app.route('/')
def index():
    conn = get_db()
    urls = conn.execute(
        'SELECT * FROM urls ORDER BY created_at DESC'
    ).fetchall()

    total_urls   = conn.execute('SELECT COUNT(*) FROM urls').fetchone()[0]
    total_clicks = conn.execute('SELECT COALESCE(SUM(clicks),0) FROM urls').fetchone()[0]
    top_url      = conn.execute('SELECT * FROM urls ORDER BY clicks DESC LIMIT 1').fetchone()

    # Clicks per day for last 7 days (for chart)
    daily_clicks = conn.execute('''
        SELECT strftime('%Y-%m-%d', clicked_at) as day, COUNT(*) as count
        FROM clicks
        WHERE clicked_at >= date('now', '-6 days')
        GROUP BY day
        ORDER BY day
    ''').fetchall()
    daily_clicks = [dict(row) for row in daily_clicks]

    conn.close()
    return render_template('index.html',
        urls=urls,
        total_urls=total_urls,
        total_clicks=total_clicks,
        top_url=top_url,
        daily_clicks=daily_clicks,
        base_url=request.host_url
    )

@app.route('/shorten', methods=['POST'])
def shorten():
    original = request.form.get('url', '').strip()
    title    = request.form.get('title', '').strip()
    custom   = request.form.get('custom_code', '').strip()

    if not original:
        return redirect(url_for('index'))

    # Add https:// if missing
    if not original.startswith(('http://', 'https://')):
        original = 'https://' + original

    conn = get_db()

    # Check if URL already shortened
    existing = conn.execute('SELECT * FROM urls WHERE original=?', (original,)).fetchone()
    if existing:
        conn.close()
        return redirect(url_for('index'))

    # Use custom code or generate one
    if custom:
        # Check custom code not taken
        taken = conn.execute('SELECT id FROM urls WHERE short_code=?', (custom,)).fetchone()
        short_code = custom if not taken else generate_short_code(original)
    else:
        short_code = generate_short_code(original)

    conn.execute(
        'INSERT INTO urls (original, short_code, title, created_at) VALUES (?,?,?,?)',
        (original, short_code, title or None, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    )
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/<short_code>')
def redirect_url(short_code):
    conn = get_db()
    row = conn.execute('SELECT * FROM urls WHERE short_code=?', (short_code,)).fetchone()
    if not row:
        conn.close()
        return render_template('404.html'), 404

    # Increment click counter
    conn.execute('UPDATE urls SET clicks = clicks + 1 WHERE id=?', (row['id'],))
    # Log click
    conn.execute('INSERT INTO clicks (url_id, clicked_at) VALUES (?,?)',
                 (row['id'], datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    conn.close()
    return redirect(row['original'], code=302)

@app.route('/delete/<int:url_id>')
def delete_url(url_id):
    conn = get_db()
    conn.execute('DELETE FROM clicks WHERE url_id=?', (url_id,))
    conn.execute('DELETE FROM urls WHERE id=?', (url_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/api/stats/<int:url_id>')
def url_stats(url_id):
    conn = get_db()
    url = conn.execute('SELECT * FROM urls WHERE id=?', (url_id,)).fetchone()
    if not url:
        return jsonify({'error': 'Not found'}), 404
    daily = conn.execute('''
        SELECT strftime('%Y-%m-%d', clicked_at) as day, COUNT(*) as count
        FROM clicks WHERE url_id=?
        GROUP BY day ORDER BY day DESC LIMIT 7
    ''', (url_id,)).fetchall()
    conn.close()
    return jsonify({
        'title': url['title'],
        'original': url['original'],
        'short_code': url['short_code'],
        'clicks': url['clicks'],
        'created_at': url['created_at'],
        'daily': [{'day': r['day'], 'count': r['count']} for r in daily]
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
