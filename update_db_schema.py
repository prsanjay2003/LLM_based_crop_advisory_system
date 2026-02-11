import sqlite3
import os

DB_NAME = "farm_data.db"

def upgrade_db():
    if not os.path.exists(DB_NAME):
        print("Database does not exist yet. It will be created on app start.")
        return

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Check if 'answer' column exists
    try:
        c.execute("SELECT answer FROM questions LIMIT 1")
        print("Column 'answer' already exists.")
    except sqlite3.OperationalError:
        print("Column 'answer' missing. Adding it...")
        try:
            c.execute("ALTER TABLE questions ADD COLUMN answer TEXT")
            conn.commit()
            print("Column 'answer' added successfully.")
        except Exception as e:
            print(f"Error adding column: {e}")
    
    conn.close()

if __name__ == "__main__":
    upgrade_db()
