import os
import sqlite3
temp_db = 'test_temp.db'
from core.database_schema import DatabaseSchema


def test_database_creation():
    try:
        if os.path.exists(temp_db):
            os.remove(temp_db)
        schema = DatabaseSchema(temp_db)
        assert schema.init_database()
        assert os.path.exists(temp_db)
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
        assert cursor.fetchone() is not None
        conn.close()
    finally:
        if os.path.exists(temp_db):
            os.remove(temp_db)

