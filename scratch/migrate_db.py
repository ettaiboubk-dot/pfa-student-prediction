from sqlalchemy import text
from src.utils.database import engine

def migrate():
    try:
        with engine.connect() as conn:
            # MySQL syntax
            conn.execute(text("ALTER TABLE predictions ADD COLUMN modules_non_valides INT DEFAULT 0"))
            conn.commit()
            print("SUCCESS: Column modules_non_valides added to predictions table.")
    except Exception as e:
        if "Duplicate column name" in str(e):
            print("INFO: Column already exists.")
        else:
            print(f"ERROR: {e}")

if __name__ == "__main__":
    migrate()
