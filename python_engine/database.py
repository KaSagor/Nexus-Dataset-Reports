import sqlite3
import os
import sys

def get_db_path() -> str:
    app_data = os.getenv("APPDATA")
    if not app_data:
        app_data = os.path.expanduser("~")
    db_dir = os.path.join(app_data, "NexusDatasetReports")
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, "app_data.db")

MIGRATIONS = [
    # Version 0 -> 1: Initial schema v1.0.0
    """
    CREATE TABLE IF NOT EXISTS uploads (
        id           TEXT PRIMARY KEY,
        filename     TEXT NOT NULL,
        file_path    TEXT NOT NULL,
        file_size    INTEGER,
        row_count    INTEGER,
        col_count    INTEGER,
        col_meta     TEXT,
        tags         TEXT DEFAULT '[]',
        uploaded_at  TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS reports (
        id           TEXT PRIMARY KEY,
        upload_id    TEXT NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
        report_type  TEXT NOT NULL,
        status       TEXT DEFAULT 'pending',
        job_id       TEXT,
        ai_narrative TEXT,
        ai_language  TEXT DEFAULT 'en',
        statistics   TEXT,
        anomalies    TEXT,
        chart_data   TEXT,
        export_path  TEXT,
        is_favorite  INTEGER DEFAULT 0,
        created_at   TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS drafts (
        id           TEXT PRIMARY KEY,
        upload_id    TEXT NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
        filter_rule  TEXT,
        message_type TEXT,
        recipient    TEXT,
        subject      TEXT,
        body         TEXT,
        created_at   TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS settings (
        key          TEXT PRIMARY KEY,
        value        TEXT,
        updated_at   TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS activity_log (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        event_type   TEXT,
        description  TEXT,
        ref_id       TEXT,
        occurred_at  TEXT DEFAULT (datetime('now'))
    );
    INSERT OR IGNORE INTO settings (key, value) VALUES
        ('locale', 'en'), ('theme', 'dark'), ('pin_enabled', 'false'),
        ('pin_hash', NULL), ('export_path', ''), ('db_version', '1');
    """
]

def get_connection() -> sqlite3.Connection:
    db_path = get_db_path()
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA cache_size = -32000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def run_migrations(conn: sqlite3.Connection):
    current_version = conn.execute("PRAGMA user_version;").fetchone()[0]
    for i, migration_sql in enumerate(MIGRATIONS):
        target_version = i + 1
        if current_version < target_version:
            conn.executescript(migration_sql)
            conn.execute(f"PRAGMA user_version = {target_version};")
            conn.commit()
            print(f"[DB] Applied migration v{target_version}")

    final_version = conn.execute("PRAGMA user_version;").fetchone()[0]
    print(f"[DB] Schema is at version {final_version}")

def init_db():
    conn = get_connection()
    run_migrations(conn)
    conn.close()
