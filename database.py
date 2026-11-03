import os
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).parent

DATA_DIR = Path(
    os.environ.get(
        "RAILWAY_VOLUME_MOUNT_PATH",
        BASE_DIR
    )
)

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DB_PATH = DATA_DIR / "assettrack.db"


# ========================================
# DATABASE CONNECTION
# ========================================

def get_connection():
    connection = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    connection.execute(
        "PRAGMA busy_timeout = 10000"
    )

    return connection


# ========================================
# INTERNAL AUDIT LOGGER
# ========================================

def _log_activity(
    connection,
    action,
    description,
    asset_id=None,
    old_value=None,
    new_value=None
):
    """
    Writes an audit record using an existing database connection.

    This prevents database locking when an asset change and its
    audit record are part of the same transaction.
    """

    connection.execute(
        """
        INSERT INTO audit_log (
            asset_id,
            action,
            description,
            old_value,
            new_value
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            asset_id,
            action,
            description,
            old_value,
            new_value
        )
    )


# ========================================
# INITIALIZE DATABASE
# ========================================

def init_db():
    connection = get_connection()

    try:
        connection.execute(
            """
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
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id INTEGER,

                action TEXT NOT NULL,
                description TEXT,

                old_value TEXT,
                new_value TEXT,

                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE SET NULL
            )
            """
        )
        
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS asset_attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                asset_id INTEGER NOT NULL,

                document_type TEXT,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                content_type TEXT,
                file_size INTEGER DEFAULT 0,

                notes TEXT,

                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE CASCADE
            )
            """
        )
        
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accessories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                asset_id INTEGER NOT NULL,

                accessory_type TEXT NOT NULL,
                serial_number TEXT,
                remarks TEXT,

                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE CASCADE
            )
            """
        )

        # --------------------------------
        # MIGRATION: ARCHIVED COLUMN
        # --------------------------------

        columns = connection.execute(
            "PRAGMA table_info(assets)"
        ).fetchall()

        column_names = [
            column["name"]
            for column in columns
        ]

        if "archived" not in column_names:
            connection.execute(
                """
                ALTER TABLE assets
                ADD COLUMN archived INTEGER DEFAULT 0
                """
            )

        # --------------------------------
        # INDEXES
        # --------------------------------

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_assets_type_archived
            ON assets(asset_type, archived)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_assets_facility
            ON assets(facility)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_assets_status
            ON assets(status)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_audit_log_asset_id
            ON audit_log(asset_id)
            """
        )
        
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_asset_attachments_asset_id
            ON asset_attachments(asset_id)
            """
        )
        
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_accessories_asset_id
            ON accessories(asset_id)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_audit_log_created_at
            ON audit_log(created_at)
            """
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# GET ASSETS BY TYPE
# ========================================

def get_assets_by_type(asset_type):
    connection = get_connection()

    try:
        assets = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE asset_type = ?
              AND COALESCE(archived, 0) = 0
            ORDER BY name ASC, serial_number ASC
            """,
            (asset_type,)
        ).fetchall()

        return assets

    finally:
        connection.close()


# ========================================
# GET ARCHIVED ASSETS BY TYPE
# ========================================

def get_archived_assets_by_type(asset_type):
    connection = get_connection()

    try:
        assets = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE asset_type = ?
              AND COALESCE(archived, 0) = 1
            ORDER BY updated_at DESC
            """,
            (asset_type,)
        ).fetchall()

        return assets

    finally:
        connection.close()


# ========================================
# GET SINGLE ASSET
# ========================================

def get_asset_by_id(asset_id):
    connection = get_connection()

    try:
        asset = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE id = ?
            """,
            (asset_id,)
        ).fetchone()

        return asset

    finally:
        connection.close()


# ========================================
# CREATE ASSET
# ========================================

def create_asset(data):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO assets (
                asset_type,
                status,
                name,
                email_address,
                facility,
                function,
                model,
                serial_number,
                computer_name,
                part_of,
                po_number,
                acquisition_date,
                eol_date,
                laptop_charger,
                monitor,
                keyboard,
                mouse,
                docking_station,
                docking_station_charger,
                type_c_rj45,
                comments,
                previous_assignee,
                remarks,
                ad
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                data["asset_type"],
                data.get("status"),
                data.get("name"),
                data.get("email_address"),
                data.get("facility"),
                data.get("function"),
                data.get("model"),
                data.get("serial_number"),
                data.get("computer_name"),
                data.get("part_of"),
                data.get("po_number"),
                data.get("acquisition_date"),
                data.get("eol_date"),
                data.get("laptop_charger"),
                data.get("monitor"),
                data.get("keyboard"),
                data.get("mouse"),
                data.get("docking_station"),
                data.get("docking_station_charger"),
                data.get("type_c_rj45"),
                data.get("comments"),
                data.get("previous_assignee"),
                data.get("remarks"),
                data.get("ad")
            )
        )

        asset_id = cursor.lastrowid

        asset_type = data.get(
            "asset_type",
            "ASSET"
        ).title()

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ASSET_CREATED",
            description=f"{asset_type} added to inventory",
            new_value=data.get("serial_number")
        )

        connection.commit()

        return asset_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# UPDATE ASSET
# ========================================

def update_asset(asset_id, data):
    connection = get_connection()

    try:
        existing_asset = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE id = ?
            """,
            (asset_id,)
        ).fetchone()

        if existing_asset is None:
            raise ValueError(
                f"Asset with ID {asset_id} was not found."
            )

        connection.execute(
            """
            UPDATE assets
            SET
                status = ?,
                name = ?,
                email_address = ?,
                facility = ?,
                function = ?,
                model = ?,
                serial_number = ?,
                computer_name = ?,
                part_of = ?,
                po_number = ?,
                acquisition_date = ?,
                eol_date = ?,
                laptop_charger = ?,
                monitor = ?,
                keyboard = ?,
                mouse = ?,
                docking_station = ?,
                docking_station_charger = ?,
                type_c_rj45 = ?,
                comments = ?,
                previous_assignee = ?,
                remarks = ?,
                ad = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data.get("status"),
                data.get("name"),
                data.get("email_address"),
                data.get("facility"),
                data.get("function"),
                data.get("model"),
                data.get("serial_number"),
                data.get("computer_name"),
                data.get("part_of"),
                data.get("po_number"),
                data.get("acquisition_date"),
                data.get("eol_date"),
                data.get("laptop_charger"),
                data.get("monitor"),
                data.get("keyboard"),
                data.get("mouse"),
                data.get("docking_station"),
                data.get("docking_station_charger"),
                data.get("type_c_rj45"),
                data.get("comments"),
                data.get("previous_assignee"),
                data.get("remarks"),
                data.get("ad"),
                asset_id
            )
        )

        # Log only meaningful changes to avoid
        # overcrowding the audit history.

        tracked_fields = {
            "status": "Status changed",
            "name": "Assigned user changed",
            "facility": "Facility changed",
            "function": "Function changed",
            "computer_name": "Computer name changed",
            "eol_date": "EOL date changed"
        }

        for field_name, description in tracked_fields.items():
            old_value = existing_asset[field_name]
            new_value = data.get(field_name)

            old_normalized = (
                str(old_value).strip()
                if old_value is not None
                else ""
            )

            new_normalized = (
                str(new_value).strip()
                if new_value is not None
                else ""
            )

            if old_normalized != new_normalized:
                _log_activity(
                    connection=connection,
                    asset_id=asset_id,
                    action="ASSET_UPDATED",
                    description=description,
                    old_value=old_normalized or None,
                    new_value=new_normalized or None
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# ARCHIVE ASSET
# ========================================

def archive_asset(asset_id):
    connection = get_connection()

    try:
        asset = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE id = ?
            """,
            (asset_id,)
        ).fetchone()

        if asset is None:
            raise ValueError(
                f"Asset with ID {asset_id} was not found."
            )

        connection.execute(
            """
            UPDATE assets
            SET
                archived = 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (asset_id,)
        )

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ASSET_ARCHIVED",
            description=(
                f"{asset['asset_type'].title()} "
                "archived from active inventory"
            ),
            old_value="ACTIVE INVENTORY",
            new_value="ARCHIVED"
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# RESTORE ASSET
# ========================================

def restore_asset(asset_id):
    connection = get_connection()

    try:
        asset = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE id = ?
            """,
            (asset_id,)
        ).fetchone()

        if asset is None:
            raise ValueError(
                f"Asset with ID {asset_id} was not found."
            )

        connection.execute(
            """
            UPDATE assets
            SET
                archived = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (asset_id,)
        )

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ASSET_RESTORED",
            description=(
                f"{asset['asset_type'].title()} "
                "restored to active inventory"
            ),
            old_value="ARCHIVED",
            new_value="ACTIVE INVENTORY"
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# ========================================
# GET ASSET ATTACHMENTS
# ========================================

def get_attachments_by_asset(asset_id):
    connection = get_connection()

    try:
        attachments = connection.execute(
            """
            SELECT *
            FROM asset_attachments
            WHERE asset_id = ?
            ORDER BY created_at DESC, id DESC
            """,
            (asset_id,)
        ).fetchall()

        return attachments

    finally:
        connection.close()


# ========================================
# GET SINGLE ATTACHMENT
# ========================================

def get_attachment_by_id(attachment_id):
    connection = get_connection()

    try:
        attachment = connection.execute(
            """
            SELECT *
            FROM asset_attachments
            WHERE id = ?
            """,
            (attachment_id,)
        ).fetchone()

        return attachment

    finally:
        connection.close()


# ========================================
# CREATE ATTACHMENT RECORD
# ========================================

def create_attachment(
    asset_id,
    document_type,
    original_filename,
    stored_filename,
    file_path,
    content_type,
    file_size,
    notes=None
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO asset_attachments (
                asset_id,
                document_type,
                original_filename,
                stored_filename,
                file_path,
                content_type,
                file_size,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                asset_id,
                document_type,
                original_filename,
                stored_filename,
                file_path,
                content_type,
                file_size,
                notes
            )
        )

        attachment_id = cursor.lastrowid

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="DOCUMENT_ATTACHED",
            description=(
                f"{document_type or 'Document'} attached"
            ),
            new_value=original_filename
        )

        connection.commit()

        return attachment_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# DELETE ATTACHMENT RECORD
# ========================================

def delete_attachment_record(attachment_id):
    connection = get_connection()

    try:
        attachment = connection.execute(
            """
            SELECT *
            FROM asset_attachments
            WHERE id = ?
            """,
            (attachment_id,)
        ).fetchone()

        if attachment is None:
            raise ValueError(
                f"Attachment with ID {attachment_id} was not found."
            )

        connection.execute(
            """
            DELETE FROM asset_attachments
            WHERE id = ?
            """,
            (attachment_id,)
        )

        _log_activity(
            connection=connection,
            asset_id=attachment["asset_id"],
            action="DOCUMENT_REMOVED",
            description=(
                f"{attachment['document_type'] or 'Document'} removed"
            ),
            old_value=attachment["original_filename"]
        )

        connection.commit()

        return attachment

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# ========================================
# DASHBOARD COUNTS
# ========================================

def get_asset_counts():
    connection = get_connection()

    try:
        laptop_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM assets
            WHERE asset_type = 'LAPTOP'
              AND COALESCE(archived, 0) = 0
            """
        ).fetchone()[0]

        desktop_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM assets
            WHERE asset_type = 'DESKTOP'
              AND COALESCE(archived, 0) = 0
            """
        ).fetchone()[0]

        return {
            "laptops": laptop_count,
            "desktops": desktop_count,
            "total": laptop_count + desktop_count
        }

    finally:
        connection.close()


# ========================================
# DASHBOARD: FACILITY
# ========================================

def get_assets_by_facility():
    connection = get_connection()

    try:
        facilities = connection.execute(
            """
            SELECT
                UPPER(TRIM(facility)) AS facility,
                COUNT(*) AS total
            FROM assets
            WHERE COALESCE(archived, 0) = 0
              AND facility IS NOT NULL
              AND TRIM(facility) != ''
            GROUP BY UPPER(TRIM(facility))
            ORDER BY total DESC, facility ASC
            """
        ).fetchall()

        return facilities

    finally:
        connection.close()


# ========================================
# DASHBOARD: STATUS
# ========================================

def get_assets_by_status():
    connection = get_connection()

    try:
        statuses = connection.execute(
            """
            SELECT
                UPPER(TRIM(status)) AS status,
                COUNT(*) AS total
            FROM assets
            WHERE COALESCE(archived, 0) = 0
              AND status IS NOT NULL
              AND TRIM(status) != ''
            GROUP BY UPPER(TRIM(status))
            ORDER BY total DESC, status ASC
            """
        ).fetchall()

        return statuses

    finally:
        connection.close()


# ========================================
# DASHBOARD: UPCOMING EOL
# ========================================

def get_upcoming_eol(limit=5):
    connection = get_connection()

    try:
        assets = connection.execute(
            """
            SELECT
                id,
                asset_type,
                serial_number,
                model,
                facility,
                eol_date
            FROM assets
            WHERE COALESCE(archived, 0) = 0
              AND eol_date IS NOT NULL
              AND TRIM(eol_date) != ''
              AND DATE(eol_date) >= DATE('now')
            ORDER BY DATE(eol_date) ASC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return assets

    finally:
        connection.close()


# ========================================
# LOG ACTIVITY
# ========================================

def log_activity(
    action,
    description,
    asset_id=None,
    old_value=None,
    new_value=None
):
    """
    Public audit logger for actions that do not already have
    an open database transaction.
    """

    connection = get_connection()

    try:
        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action=action,
            description=description,
            old_value=old_value,
            new_value=new_value
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# GET RECENT ACTIVITY
# ========================================

def get_recent_activity(limit=3):
    connection = get_connection()

    try:
        activities = connection.execute(
            """
            SELECT
                audit_log.*,
                assets.asset_type,
                assets.serial_number,
                assets.model
            FROM audit_log
            LEFT JOIN assets
                ON audit_log.asset_id = assets.id
            ORDER BY
                audit_log.created_at DESC,
                audit_log.id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return activities

    finally:
        connection.close()


# ========================================
# GET FULL AUDIT LOG
# ========================================

def get_audit_log():
    connection = get_connection()

    try:

        activities = connection.execute(
            """
            SELECT
                audit_log.id,
                audit_log.asset_id,
                audit_log.action,
                audit_log.description,
                audit_log.old_value,
                audit_log.new_value,
                audit_log.created_at,

                assets.asset_type,
                assets.serial_number,
                assets.model

            FROM audit_log

            LEFT JOIN assets
                ON audit_log.asset_id = assets.id

            ORDER BY
                audit_log.created_at DESC,
                audit_log.id DESC
            """
        ).fetchall()

        return activities

    finally:

        connection.close()
        
        
# ========================================
# GET ARCHIVED ASSETS
# ========================================

def get_archived_assets():
    connection = get_connection()

    try:
        assets = connection.execute(
            """
            SELECT *
            FROM assets
            WHERE COALESCE(archived, 0) = 1
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()

        return assets

    finally:

        connection.close()
        
# ========================================
# GET ASSET HISTORY
# ========================================

def get_asset_history(asset_id):
    connection = get_connection()

    try:

        activities = connection.execute(
            """
            SELECT
                audit_log.id,
                audit_log.asset_id,
                audit_log.action,
                audit_log.description,
                audit_log.old_value,
                audit_log.new_value,
                audit_log.created_at

            FROM audit_log

            WHERE audit_log.asset_id = ?

            ORDER BY
                audit_log.created_at DESC,
                audit_log.id DESC
            """,
            (asset_id,)
        ).fetchall()

        return activities

    finally:

        connection.close()
        
# ========================================
# GET ASSET ACCESSORIES
# ========================================

def get_accessories_by_asset(asset_id):
    connection = get_connection()

    try:
        accessories = connection.execute(
            """
            SELECT *
            FROM accessories
            WHERE asset_id = ?
            ORDER BY accessory_type ASC, id ASC
            """,
            (asset_id,)
        ).fetchall()

        return accessories

    finally:
        connection.close()


# ========================================
# ADD ACCESSORY
# ========================================

def add_accessory(
    asset_id,
    accessory_type,
    serial_number=None,
    remarks=None
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO accessories (
                asset_id,
                accessory_type,
                serial_number,
                remarks
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                asset_id,
                accessory_type.strip(),
                serial_number.strip()
                if serial_number else None,
                remarks.strip()
                if remarks else None
            )
        )

        accessory_id = cursor.lastrowid

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ACCESSORY_ADDED",
            description=(
                f"{accessory_type.strip()} added"
            ),
            new_value=(
                serial_number.strip()
                if serial_number else None
            )
        )

        connection.commit()

        return accessory_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# UPDATE ACCESSORY
# ========================================

def update_accessory(
    accessory_id,
    accessory_type,
    serial_number=None,
    remarks=None
):
    connection = get_connection()

    try:
        existing = connection.execute(
            """
            SELECT *
            FROM accessories
            WHERE id = ?
            """,
            (accessory_id,)
        ).fetchone()

        if existing is None:
            raise ValueError(
                f"Accessory with ID {accessory_id} was not found."
            )

        connection.execute(
            """
            UPDATE accessories
            SET
                accessory_type = ?,
                serial_number = ?,
                remarks = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                accessory_type.strip(),
                serial_number.strip()
                if serial_number else None,
                remarks.strip()
                if remarks else None,
                accessory_id
            )
        )

        _log_activity(
            connection=connection,
            asset_id=existing["asset_id"],
            action="ACCESSORY_UPDATED",
            description=(
                f"{accessory_type.strip()} updated"
            ),
            old_value=existing["serial_number"],
            new_value=(
                serial_number.strip()
                if serial_number else None
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ========================================
# DELETE ACCESSORY
# ========================================

def delete_accessory(accessory_id):
    connection = get_connection()

    try:
        accessory = connection.execute(
            """
            SELECT *
            FROM accessories
            WHERE id = ?
            """,
            (accessory_id,)
        ).fetchone()

        if accessory is None:
            raise ValueError(
                f"Accessory with ID {accessory_id} was not found."
            )

        connection.execute(
            """
            DELETE FROM accessories
            WHERE id = ?
            """,
            (accessory_id,)
        )

        _log_activity(
            connection=connection,
            asset_id=accessory["asset_id"],
            action="ACCESSORY_REMOVED",
            description=(
                f"{accessory['accessory_type']} removed"
            ),
            old_value=accessory["serial_number"]
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()