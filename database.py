import sqlite3
import datetime

DB_NAME = "farm_data.db"

def init_db():
    """Initialize the database with the questions table."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # EXPERIMENTAL: Drop table if schema mismatch issues persist or to reset state
    # In a real app we'd use migration, but here we just ensure 'answer' column exists by fresh start if needed.
    # To be safe, we'll try to add column if missing, OR just rely on the create statement if table doesn't exist.
    
    # Let's forcibly ensure the table has the right schema by creating if not exists
    # but since users reported issues, let's try a migration approach:
    try:
        c.execute("ALTER TABLE questions ADD COLUMN answer TEXT")
    except sqlite3.OperationalError:
        # Column likely already exists
        pass
        
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT NOT NULL,
            location TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check if table is empty, if so add some demo data
    c.execute('SELECT count(*) FROM questions')
    if c.fetchone()[0] == 0:
        demo_data = [
            ("Ramesh", "Tumakuru", "Paddy leaves yellowing after heavy rain – what should I do?", "Check for nitrogen deficiency and waterlogging. Apply split dose carbamide and improve drainage."),
            ("Lakshmi", "Mandya", "Is neem oil enough for brown planthopper?", "Neem oil helps early; if severe, use safer recommended insecticides only as per ICAR guidelines.")
        ]
        c.executemany('INSERT INTO questions (user, location, question, answer) VALUES (?, ?, ?, ?)', demo_data)
        conn.commit()
    
    conn.close()

def add_question(user, location, question, answer=None):
    """Add a new question to the database."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO questions (user, location, question, answer) VALUES (?, ?, ?, ?)', 
              (user, location, question, answer))
    conn.commit()
    conn.close()

def delete_question(question_id):
    """Delete a question by ID."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM questions WHERE id = ?', (question_id,))
    conn.commit()
    conn.close()

def get_questions():
    """Retrieve all questions ordered by timestamp descending."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM questions ORDER BY timestamp DESC')
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def init_analytics_db():
    """Initialize the database with the yields table for analytics."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS yields (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            season TEXT NOT NULL,
            crop TEXT NOT NULL,
            yield_ton_per_ha REAL,
            water_saving_pct REAL,
            fert_saving_pct REAL,
            co2_saved_kg REAL
        )
    ''')
    
    # Seed data if empty
    c.execute('SELECT count(*) FROM yields')
    if c.fetchone()[0] == 0:
        demo_data = [
            ("Kharif 2023", "Paddy", 4.2, 10, 12, 35),
            ("Rabi 2023", "Ragi", 4.0, 14, 18, 47),
            ("Kharif 2024", "Paddy", 4.8, 20, 26, 52),
            ("Rabi 2024", "Groundnut", 4.9, 24, 30, 60)
        ]
        c.executemany('''
            INSERT INTO yields (season, crop, yield_ton_per_ha, water_saving_pct, fert_saving_pct, co2_saved_kg)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', demo_data)
        conn.commit()
    
    conn.close()

def get_analytics_data():
    """Fetch yield history for visualization."""
    init_analytics_db() # Ensure initialized
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM yields')
    rows = c.fetchall()
    conn.close()
    
    # Transform to list of dicts
    data = [dict(row) for row in rows]
    
    # Return structure expected by frontend
    return {
        "seasons": [r["season"] for r in data],
        "yield_t_ha": [r["yield_ton_per_ha"] for r in data],
        "water_saving_pct": [r["water_saving_pct"] for r in data],
        "fert_saving_pct": [r["fert_saving_pct"] for r in data],
        "co2_saved_kg": [r["co2_saved_kg"] for r in data]
    }
