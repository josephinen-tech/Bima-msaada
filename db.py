import sqlite3
import hashlib
import re

DB_NAME = "bima_msaada.db"

NICKNAME_WORDS = ["Farmer", "Rider", "Trader", "Neighbor", "Mama", "Baba", "Dada", "Kaka"]

COMMUNITY_SEED_REVIEWS = [
    ("+254700000101", "Cheche", "car", "CIC", "5", "Claim follow-up was clear and the garage approval came through fast."),
    ("+254700000102", "Amina_Nairobi", "car", "Directline", "4", "Good price for third party cover, but customer care needs patience."),
    ("+254700000103", "Mwangi_Farm", "farm", "APA", "5", "The drought payout helped us buy seed for the next season."),
    ("+254700000104", "Njeri_Market", "farm", "CIC", "4", "Easy to understand once the agent explained what rainfall data means."),
    ("+254700000105", "Otieno_Kisumu", "health", "Jubilee", "5", "Hospital admission was smooth. I only paid for items outside the cover."),
    ("+254700000106", "Mama_Brian", "health", "AAR", "4", "Clinics are many and the card worked without many questions."),
    ("+254700000107", "Kiptoo_Eldoret", "life", "Britam", "4", "The savings part makes it easier to keep paying every month."),
    ("+254700000108", "Wanjiku_Home", "property", "Heritage", "5", "The assessor came two days after we reported storm damage."),
    ("+254700000109", "Salim_Coast", "travel", "Jubilee", "4", "Lost luggage claim needed receipts, but the process was explained well."),
    ("+254700000110", "Codex_Helper", "travel", "Britam", "5", "Clear emergency contacts and a simple checklist before travelling."),
]


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviewers (
            phone_number TEXT PRIMARY KEY,
            nickname TEXT UNIQUE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT,
            sector TEXT,
            company TEXT,
            rating TEXT,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def seed_community_data():
    conn = get_connection()
    for phone_number, nickname, sector, company, rating, comment in COMMUNITY_SEED_REVIEWS:
        conn.execute(
            "INSERT OR IGNORE INTO reviewers (phone_number, nickname) VALUES (?, ?)",
            (phone_number, nickname)
        )
        existing = conn.execute("""
            SELECT id FROM reviews
            WHERE phone_number = ? AND sector = ? AND company = ? AND comment = ?
        """, (phone_number, sector, company, comment)).fetchone()
        if existing:
            continue
        conn.execute(
            "INSERT INTO reviews (phone_number, sector, company, rating, comment) VALUES (?, ?, ?, ?, ?)",
            (phone_number, sector, company, rating, comment)
        )
    conn.commit()
    conn.close()


def get_or_create_nickname(phone_number):
    conn = get_connection()
    existing = conn.execute(
        "SELECT nickname FROM reviewers WHERE phone_number = ?",
        (phone_number,)
    ).fetchone()

    if existing:
        conn.close()
        return existing["nickname"]

    digest = hashlib.md5(phone_number.encode()).hexdigest()
    word = NICKNAME_WORDS[int(digest, 16) % len(NICKNAME_WORDS)]
    number = int(digest, 16) % 100
    nickname = f"{word}_{number}"

    conn.execute(
        "INSERT INTO reviewers (phone_number, nickname) VALUES (?, ?)",
        (phone_number, nickname)
    )
    conn.commit()
    conn.close()
    return nickname


def clean_nickname(nickname):
    nickname = re.sub(r"[^A-Za-z0-9_]", "_", nickname.strip())
    nickname = re.sub(r"_+", "_", nickname).strip("_")
    return nickname[:24] or "Community_User"


def get_or_create_web_reviewer(nickname):
    nickname = clean_nickname(nickname)
    conn = get_connection()
    existing = conn.execute(
        "SELECT phone_number, nickname FROM reviewers WHERE nickname = ?",
        (nickname,)
    ).fetchone()

    if existing:
        conn.close()
        return existing["phone_number"], existing["nickname"]

    digest = hashlib.md5(f"web:{nickname.lower()}".encode()).hexdigest()
    phone_number = f"web:{digest[:16]}"
    conn.execute(
        "INSERT INTO reviewers (phone_number, nickname) VALUES (?, ?)",
        (phone_number, nickname)
    )
    conn.commit()
    conn.close()
    return phone_number, nickname


def add_review(phone_number, sector, company, rating, comment):
    nickname = get_or_create_nickname(phone_number)
    conn = get_connection()
    conn.execute(
        "INSERT INTO reviews (phone_number, sector, company, rating, comment) VALUES (?, ?, ?, ?, ?)",
        (phone_number, sector, company, rating, comment)
    )
    conn.commit()
    conn.close()
    return nickname


def add_app_review(nickname, sector, company, rating, comment):
    phone_number, nickname = get_or_create_web_reviewer(nickname)
    conn = get_connection()
    conn.execute(
        "INSERT INTO reviews (phone_number, sector, company, rating, comment) VALUES (?, ?, ?, ?, ?)",
        (phone_number, sector, company, rating, comment)
    )
    conn.commit()
    conn.close()
    return nickname


def get_reviews(sector, company):
    conn = get_connection()
    rows = conn.execute("""
        SELECT reviewers.nickname, reviews.rating, reviews.comment, reviews.created_at
        FROM reviews
        JOIN reviewers ON reviews.phone_number = reviewers.phone_number
        WHERE reviews.sector = ? AND reviews.company = ?
        ORDER BY reviews.created_at DESC
    """, (sector, company)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_average_rating(sector, company):
    """Returns (average, count) for a sector/company pair.
    average is None if there are no reviews yet."""
    conn = get_connection()
    row = conn.execute("""
        SELECT ROUND(AVG(CAST(rating AS INTEGER)), 1) AS average, COUNT(*) AS count
        FROM reviews
        WHERE sector = ? AND company = ?
    """, (sector, company)).fetchone()
    conn.close()
    return row["average"], row["count"]


# Auto-create tables the first time this module is imported anywhere,
# so app.py never has to remember a separate setup step.
init_db()
seed_community_data()
