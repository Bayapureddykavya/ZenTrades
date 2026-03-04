import sqlite3
import os
from pathlib import Path

class VersionManager:
    """Manages the current version of account schemas."""
    
    def __init__(self, base_dir: Path):
        self.db_dir = base_dir / "db"
        self.db_path = self.db_dir / "accounts.db"
        self.init_db()

    def init_db(self):
        self.db_dir.mkdir(exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            account_id TEXT PRIMARY KEY,
            company_name TEXT,
            current_version INTEGER
        )
        ''')
        conn.commit()
        conn.close()

    def get_version(self, account_id: str) -> int:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT current_version FROM accounts WHERE account_id=?", (account_id,))
        row = c.fetchone()
        conn.close()
        return row[0] if row else 0

    def update_version(self, account_id: str, company_name: str, version: int):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
        INSERT INTO accounts(account_id, company_name, current_version)
        VALUES (?, ?, ?)
        ON CONFLICT(account_id)
        DO UPDATE SET current_version=excluded.current_version
        ''', (account_id, company_name, version))
        conn.commit()
        conn.close()
