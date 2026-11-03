import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "assettrack.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            asset_type TEXT NOT NULL,
            status TEXT,

            name TEXT,
            email_address TEXT,
            facility TEXT,
            function TEXT,

            model TEXT,
            serial_number TEXT UNIQUE,
            computer_name TEXT,

            part_of TEXT,
            po_number TEXT,
            acquisition_date TEXT,
            eol_date TEXT,

            laptop_charger TEXT,
            monitor TEXT,
            keyboard TEXT,
            mouse TEXT,
            docking_station TEXT,
            docking_station_charger TEXT,
            type_c_rj45 TEXT,

            comments TEXT,
            previous_assignee TEXT,
            remarks TEXT,
            ad TEXT,

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def get_assets_by_type(asset_type):
    connection = get_connection()

    assets = connection.execute(
        """
        SELECT *
        FROM assets
        WHERE asset_type = ?
        ORDER BY name ASC
        """,
        (asset_type,)
    ).fetchall()

    connection.close()

    return assets


def get_asset_counts():
    connection = get_connection()

    laptop_count = connection.execute(
        "SELECT COUNT(*) FROM assets WHERE asset_type = 'LAPTOP'"
    ).fetchone()[0]

    desktop_count = connection.execute(
        "SELECT COUNT(*) FROM assets WHERE asset_type = 'DESKTOP'"
    ).fetchone()[0]

    connection.close()

    return {
        "laptops": laptop_count,
        "desktops": desktop_count,
        "total": laptop_count + desktop_count
    }