import os
import sqlite3

from pathlib import Path


# ========================================
# DATABASE CONFIGURATION
# ========================================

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
# VALUE HELPERS
# ========================================

def _clean_value(value):

    if value is None:
        return None

    cleaned_value = str(value).strip()

    if not cleaned_value:
        return None

    return cleaned_value


def _clean_text(value):

    cleaned_value = _clean_value(value)

    return cleaned_value or ""


def _normalize_user_status(status):

    normalized_status = str(
        status or "ACTIVE"
    ).strip().upper()

    if normalized_status not in {
        "ACTIVE",
        "INACTIVE"
    }:
        normalized_status = "ACTIVE"

    return normalized_status


# Backwards-compatible helper name used
# by existing User functions.

def _clean_user_value(value):

    return _clean_value(value)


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

        # ========================================
        # ASSETS
        # ========================================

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

                archived INTEGER DEFAULT 0,

                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                updated_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


        # ========================================
        # AUDIT LOG
        # ========================================

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                asset_id INTEGER,

                action TEXT NOT NULL,
                description TEXT,

                old_value TEXT,
                new_value TEXT,

                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE SET NULL
            )
            """
        )


        # ========================================
        # ASSET ATTACHMENTS
        # ========================================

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

                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE CASCADE
            )
            """
        )


        # ========================================
        # ACCESSORIES
        # ========================================

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accessories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                asset_id INTEGER NOT NULL,

                accessory_type TEXT NOT NULL,
                serial_number TEXT,
                remarks TEXT,

                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                updated_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE CASCADE
            )
            """
        )


        # ========================================
        # DESKTOP USERS
        # ========================================

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS desktop_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                asset_id INTEGER NOT NULL,

                name TEXT NOT NULL,
                email_address TEXT,

                created_at DATETIME
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (asset_id)
                    REFERENCES assets(id)
                    ON DELETE CASCADE
            )
            """
        )


        # ========================================
        # USER DIRECTORY
        # ========================================

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                employee_id TEXT,
                name TEXT NOT NULL,
                email_address TEXT,

                facility TEXT,
                function TEXT,
                position TEXT,

                status TEXT NOT NULL
                    DEFAULT 'ACTIVE',

                created_at DATETIME
                    NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                updated_at DATETIME
                    NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


        # ========================================
        # MIGRATIONS
        # ========================================

        asset_columns = connection.execute(
            "PRAGMA table_info(assets)"
        ).fetchall()

        asset_column_names = {
            column["name"]
            for column in asset_columns
        }

        if "archived" not in asset_column_names:

            connection.execute(
                """
                ALTER TABLE assets
                ADD COLUMN archived INTEGER DEFAULT 0
                """
            )


        # ========================================
        # ASSET INDEXES
        # ========================================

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


        # ========================================
        # AUDIT INDEXES
        # ========================================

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
            idx_audit_log_created_at
            ON audit_log(created_at)
            """
        )


        # ========================================
        # ATTACHMENT INDEXES
        # ========================================

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_asset_attachments_asset_id
            ON asset_attachments(asset_id)
            """
        )


        # ========================================
        # ACCESSORY INDEXES
        # ========================================

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_accessories_asset_id
            ON accessories(asset_id)
            """
        )


        # ========================================
        # DESKTOP USER INDEXES
        # ========================================

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_desktop_users_asset_id
            ON desktop_users(asset_id)
            """
        )


        # ========================================
        # USER DIRECTORY INDEXES
        # ========================================

        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_employee_id_unique
            ON users(
                UPPER(TRIM(employee_id))
            )
            WHERE employee_id IS NOT NULL
              AND TRIM(employee_id) != ''
            """
        )

        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_email_unique
            ON users(
                LOWER(TRIM(email_address))
            )
            WHERE email_address IS NOT NULL
              AND TRIM(email_address) != ''
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_users_name
            ON users(name)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_users_facility
            ON users(facility)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_users_function
            ON users(function)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_users_status
            ON users(status)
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

        return connection.execute(
            """
            SELECT *
            FROM assets
            WHERE UPPER(asset_type) = UPPER(?)
              AND COALESCE(archived, 0) = 0
            ORDER BY
                CASE
                    WHEN name IS NULL
                      OR TRIM(name) = ''
                    THEN 1
                    ELSE 0
                END,
                name COLLATE NOCASE ASC,
                serial_number COLLATE NOCASE ASC
            """,
            (asset_type,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET ARCHIVED ASSETS BY TYPE
# ========================================

def get_archived_assets_by_type(asset_type):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM assets
            WHERE UPPER(asset_type) = UPPER(?)
              AND COALESCE(archived, 0) = 1
            ORDER BY
                updated_at DESC,
                id DESC
            """,
            (asset_type,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET ALL ARCHIVED ASSETS
# ========================================

def get_archived_assets():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM assets
            WHERE COALESCE(archived, 0) = 1
            ORDER BY
                updated_at DESC,
                id DESC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET SINGLE ASSET
# ========================================

def get_asset_by_id(asset_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM assets
            WHERE id = ?
            """,
            (asset_id,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# CHECK SERIAL NUMBER
# ========================================

def serial_number_exists(
    serial_number,
    exclude_asset_id=None
):

    serial_number = _clean_value(
        serial_number
    )

    if serial_number is None:
        return None

    connection = get_connection()

    try:

        if exclude_asset_id is None:

            return connection.execute(
                """
                SELECT
                    id,
                    asset_type,
                    model,
                    serial_number
                FROM assets
                WHERE UPPER(TRIM(serial_number))
                    = UPPER(TRIM(?))
                LIMIT 1
                """,
                (serial_number,)
            ).fetchone()

        return connection.execute(
            """
            SELECT
                id,
                asset_type,
                model,
                serial_number
            FROM assets
            WHERE UPPER(TRIM(serial_number))
                = UPPER(TRIM(?))
              AND id != ?
            LIMIT 1
            """,
            (
                serial_number,
                exclude_asset_id
            )
        ).fetchone()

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
                _clean_text(
                    data.get("asset_type")
                ).upper(),

                _clean_value(
                    data.get("status")
                ),

                _clean_value(
                    data.get("name")
                ),

                _clean_value(
                    data.get("email_address")
                ),

                _clean_value(
                    data.get("facility")
                ),

                _clean_value(
                    data.get("function")
                ),

                _clean_value(
                    data.get("model")
                ),

                _clean_value(
                    data.get("serial_number")
                ),

                _clean_value(
                    data.get("computer_name")
                ),

                _clean_value(
                    data.get("part_of")
                ),

                _clean_value(
                    data.get("po_number")
                ),

                _clean_value(
                    data.get("acquisition_date")
                ),

                _clean_value(
                    data.get("eol_date")
                ),

                _clean_value(
                    data.get("laptop_charger")
                ),

                _clean_value(
                    data.get("monitor")
                ),

                _clean_value(
                    data.get("keyboard")
                ),

                _clean_value(
                    data.get("mouse")
                ),

                _clean_value(
                    data.get("docking_station")
                ),

                _clean_value(
                    data.get(
                        "docking_station_charger"
                    )
                ),

                _clean_value(
                    data.get("type_c_rj45")
                ),

                _clean_value(
                    data.get("comments")
                ),

                _clean_value(
                    data.get("previous_assignee")
                ),

                _clean_value(
                    data.get("remarks")
                ),

                _clean_value(
                    data.get("ad")
                )
            )
        )

        asset_id = cursor.lastrowid

        asset_type = (
            _clean_text(
                data.get("asset_type")
            )
            or "ASSET"
        ).title()

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ASSET_CREATED",
            description=(
                f"{asset_type} added to inventory"
            ),
            new_value=_clean_value(
                data.get("serial_number")
            )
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
                f"Asset with ID {asset_id} "
                "was not found."
            )

        update_values = {
            "status": _clean_value(
                data.get("status")
            ),

            "name": _clean_value(
                data.get("name")
            ),

            "email_address": _clean_value(
                data.get("email_address")
            ),

            "facility": _clean_value(
                data.get("facility")
            ),

            "function": _clean_value(
                data.get("function")
            ),

            "model": _clean_value(
                data.get("model")
            ),

            "serial_number": _clean_value(
                data.get("serial_number")
            ),

            "computer_name": _clean_value(
                data.get("computer_name")
            ),

            "part_of": _clean_value(
                data.get("part_of")
            ),

            "po_number": _clean_value(
                data.get("po_number")
            ),

            "acquisition_date": _clean_value(
                data.get("acquisition_date")
            ),

            "eol_date": _clean_value(
                data.get("eol_date")
            ),

            "laptop_charger": _clean_value(
                data.get("laptop_charger")
            ),

            "monitor": _clean_value(
                data.get("monitor")
            ),

            "keyboard": _clean_value(
                data.get("keyboard")
            ),

            "mouse": _clean_value(
                data.get("mouse")
            ),

            "docking_station": _clean_value(
                data.get("docking_station")
            ),

            "docking_station_charger":
                _clean_value(
                    data.get(
                        "docking_station_charger"
                    )
                ),

            "type_c_rj45": _clean_value(
                data.get("type_c_rj45")
            ),

            "comments": _clean_value(
                data.get("comments")
            ),

            "previous_assignee":
                _clean_value(
                    data.get("previous_assignee")
                ),

            "remarks": _clean_value(
                data.get("remarks")
            ),

            "ad": _clean_value(
                data.get("ad")
            )
        }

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
                update_values["status"],
                update_values["name"],
                update_values["email_address"],
                update_values["facility"],
                update_values["function"],
                update_values["model"],
                update_values["serial_number"],
                update_values["computer_name"],
                update_values["part_of"],
                update_values["po_number"],
                update_values["acquisition_date"],
                update_values["eol_date"],
                update_values["laptop_charger"],
                update_values["monitor"],
                update_values["keyboard"],
                update_values["mouse"],
                update_values["docking_station"],
                update_values[
                    "docking_station_charger"
                ],
                update_values["type_c_rj45"],
                update_values["comments"],
                update_values[
                    "previous_assignee"
                ],
                update_values["remarks"],
                update_values["ad"],
                asset_id
            )
        )

        tracked_fields = {
            "status": "Status changed",
            "name": "Assigned user changed",
            "facility": "Facility changed",
            "function": "Function changed",
            "computer_name":
                "Computer name changed",
            "eol_date": "EOL date changed"
        }

        for field_name, description in (
            tracked_fields.items()
        ):

            old_value = _clean_value(
                existing_asset[field_name]
            )

            new_value = update_values[
                field_name
            ]

            if old_value != new_value:

                _log_activity(
                    connection=connection,
                    asset_id=asset_id,
                    action="ASSET_UPDATED",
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
                f"Asset with ID {asset_id} "
                "was not found."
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
                f"Asset with ID {asset_id} "
                "was not found."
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
# DASHBOARD COUNTS
# ========================================

def get_asset_counts():

    connection = get_connection()

    try:

        counts = connection.execute(
            """
            SELECT
                SUM(
                    CASE
                        WHEN asset_type = 'LAPTOP'
                        THEN 1
                        ELSE 0
                    END
                ) AS laptops,

                SUM(
                    CASE
                        WHEN asset_type = 'DESKTOP'
                        THEN 1
                        ELSE 0
                    END
                ) AS desktops,

                COUNT(*) AS total

            FROM assets

            WHERE COALESCE(archived, 0) = 0
            """
        ).fetchone()

        return {
            "laptops":
                counts["laptops"] or 0,

            "desktops":
                counts["desktops"] or 0,

            "total":
                counts["total"] or 0
        }

    finally:

        connection.close()


# ========================================
# DASHBOARD BY FACILITY
# ========================================

def get_assets_by_facility():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT
                UPPER(TRIM(facility))
                    AS facility,

                COUNT(*) AS total

            FROM assets

            WHERE COALESCE(archived, 0) = 0
              AND facility IS NOT NULL
              AND TRIM(facility) != ''

            GROUP BY
                UPPER(TRIM(facility))

            ORDER BY
                total DESC,
                facility ASC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# DASHBOARD BY STATUS
# ========================================

def get_assets_by_status():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT
                UPPER(TRIM(status))
                    AS status,

                COUNT(*) AS total

            FROM assets

            WHERE COALESCE(archived, 0) = 0
              AND status IS NOT NULL
              AND TRIM(status) != ''

            GROUP BY
                UPPER(TRIM(status))

            ORDER BY
                total DESC,
                status ASC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# DASHBOARD UPCOMING EOL
# ========================================

def get_upcoming_eol(limit=5):

    connection = get_connection()

    try:

        return connection.execute(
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
              AND DATE(eol_date)
                    >= DATE('now')

            ORDER BY
                DATE(eol_date) ASC

            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# PUBLIC AUDIT LOGGER
# ========================================

def log_activity(
    action,
    description,
    asset_id=None,
    old_value=None,
    new_value=None
):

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

        return connection.execute(
            """
            SELECT
                audit_log.*,

                assets.asset_type,
                assets.serial_number,
                assets.model

            FROM audit_log

            LEFT JOIN assets
                ON audit_log.asset_id
                    = assets.id

            ORDER BY
                audit_log.created_at DESC,
                audit_log.id DESC

            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET FULL AUDIT LOG
# ========================================

def get_audit_log():

    connection = get_connection()

    try:

        return connection.execute(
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
                ON audit_log.asset_id
                    = assets.id

            ORDER BY
                audit_log.created_at DESC,
                audit_log.id DESC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET ASSET HISTORY
# ========================================

def get_asset_history(asset_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT
                id,
                asset_id,
                action,
                description,
                old_value,
                new_value,
                created_at

            FROM audit_log

            WHERE asset_id = ?

            ORDER BY
                created_at DESC,
                id DESC
            """,
            (asset_id,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET ASSET ACCESSORIES
# ========================================

def get_accessories_by_asset(asset_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM accessories
            WHERE asset_id = ?
            ORDER BY
                accessory_type COLLATE NOCASE ASC,
                id ASC
            """,
            (asset_id,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET SINGLE ACCESSORY
# ========================================

def get_accessory_by_id(accessory_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM accessories
            WHERE id = ?
            """,
            (accessory_id,)
        ).fetchone()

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

    accessory_type = _clean_value(
        accessory_type
    )

    if accessory_type is None:

        raise ValueError(
            "Accessory type is required."
        )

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
                accessory_type,
                _clean_value(serial_number),
                _clean_value(remarks)
            )
        )

        accessory_id = cursor.lastrowid

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="ACCESSORY_ADDED",
            description=(
                f"{accessory_type} added"
            ),
            new_value=(
                _clean_value(serial_number)
                or accessory_type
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

    accessory_type = _clean_value(
        accessory_type
    )

    if accessory_type is None:

        raise ValueError(
            "Accessory type is required."
        )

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
                f"Accessory with ID "
                f"{accessory_id} was not found."
            )

        new_serial = _clean_value(
            serial_number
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
                accessory_type,
                new_serial,
                _clean_value(remarks),
                accessory_id
            )
        )

        _log_activity(
            connection=connection,
            asset_id=existing["asset_id"],
            action="ACCESSORY_UPDATED",
            description=(
                f"{accessory_type} updated"
            ),
            old_value=existing["serial_number"],
            new_value=new_serial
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
                f"Accessory with ID "
                f"{accessory_id} was not found."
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
                f"{accessory['accessory_type']} "
                "removed"
            ),
            old_value=accessory[
                "serial_number"
            ]
        )

        connection.commit()

        return accessory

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

        return connection.execute(
            """
            SELECT *
            FROM asset_attachments
            WHERE asset_id = ?
            ORDER BY
                created_at DESC,
                id DESC
            """,
            (asset_id,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET SINGLE ATTACHMENT
# ========================================

def get_attachment_by_id(attachment_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM asset_attachments
            WHERE id = ?
            """,
            (attachment_id,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# CREATE ATTACHMENT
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
                _clean_value(document_type),
                original_filename,
                stored_filename,
                file_path,
                content_type,
                file_size,
                _clean_value(notes)
            )
        )

        attachment_id = cursor.lastrowid

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="DOCUMENT_ATTACHED",
            description=(
                f"{document_type or 'Document'} "
                "attached"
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
# DELETE ATTACHMENT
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
                f"Attachment with ID "
                f"{attachment_id} was not found."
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
                f"{attachment['document_type'] or 'Document'} "
                "removed"
            ),
            old_value=attachment[
                "original_filename"
            ]
        )

        connection.commit()

        return attachment

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ========================================
# ADD DESKTOP USER
# ========================================

def add_desktop_user(
    asset_id,
    name,
    email_address=""
):

    name = _clean_value(name)

    if name is None:

        raise ValueError(
            "Desktop user name is required."
        )

    email_address = _clean_value(
        email_address
    )

    if email_address is not None:
        email_address = email_address.lower()

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO desktop_users (
                asset_id,
                name,
                email_address
            )
            VALUES (?, ?, ?)
            """,
            (
                asset_id,
                name,
                email_address
            )
        )

        desktop_user_id = (
            cursor.lastrowid
        )

        _log_activity(
            connection=connection,
            asset_id=asset_id,
            action="DESKTOP_USER_ADDED",
            description=(
                f"{name} assigned to desktop"
            ),
            new_value=(
                email_address
                or name
            )
        )

        connection.commit()

        return desktop_user_id

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ========================================
# GET DESKTOP USERS
# ========================================

def get_desktop_users(asset_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM desktop_users
            WHERE asset_id = ?
            ORDER BY
                name COLLATE NOCASE ASC,
                id ASC
            """,
            (asset_id,)
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET DESKTOP USER
# ========================================

def get_desktop_user_by_id(user_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM desktop_users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# DELETE DESKTOP USER
# ========================================

def delete_desktop_user(user_id):

    connection = get_connection()

    try:

        user = connection.execute(
            """
            SELECT *
            FROM desktop_users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if user is None:

            raise ValueError(
                f"Desktop user with ID "
                f"{user_id} was not found."
            )

        connection.execute(
            """
            DELETE FROM desktop_users
            WHERE id = ?
            """,
            (user_id,)
        )

        _log_activity(
            connection=connection,
            asset_id=user["asset_id"],
            action="DESKTOP_USER_REMOVED",
            description=(
                f"{user['name']} removed "
                "from desktop"
            ),
            old_value=(
                user["email_address"]
                or user["name"]
            )
        )

        connection.commit()

        return user

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ========================================
# GET ALL USERS
# ========================================

def get_users():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM users
            ORDER BY
                CASE
                    WHEN status = 'ACTIVE'
                    THEN 0
                    ELSE 1
                END,

                name COLLATE NOCASE ASC,
                id DESC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET ACTIVE USERS
# ========================================

def get_active_users():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM users
            WHERE UPPER(status) = 'ACTIVE'
            ORDER BY
                name COLLATE NOCASE ASC,
                id ASC
            """
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET USER BY ID
# ========================================

def get_user_by_id(user_id):

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# GET USER BY EMPLOYEE ID
# ========================================

def get_user_by_employee_id(employee_id):

    employee_id = _clean_value(
        employee_id
    )

    if employee_id is None:
        return None

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM users
            WHERE UPPER(TRIM(employee_id))
                = UPPER(TRIM(?))
            LIMIT 1
            """,
            (employee_id,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# GET USER BY EMAIL
# ========================================

def get_user_by_email(email_address):

    email_address = _clean_value(
        email_address
    )

    if email_address is None:
        return None

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT *
            FROM users
            WHERE LOWER(TRIM(email_address))
                = LOWER(TRIM(?))
            LIMIT 1
            """,
            (email_address,)
        ).fetchone()

    finally:

        connection.close()


# ========================================
# CHECK USER DUPLICATES
# ========================================

def user_duplicate_exists(
    employee_id=None,
    email_address=None,
    exclude_user_id=None
):

    employee_id = _clean_value(
        employee_id
    )

    email_address = _clean_value(
        email_address
    )

    connection = get_connection()

    try:

        if employee_id is not None:

            query = """
                SELECT id, name
                FROM users
                WHERE UPPER(TRIM(employee_id))
                    = UPPER(TRIM(?))
            """

            parameters = [employee_id]

            if exclude_user_id is not None:

                query += " AND id != ?"

                parameters.append(
                    exclude_user_id
                )

            query += " LIMIT 1"

            employee_match = (
                connection.execute(
                    query,
                    parameters
                ).fetchone()
            )

            if employee_match is not None:

                return {
                    "field": "employee_id",
                    "user": employee_match
                }

        if email_address is not None:

            query = """
                SELECT id, name
                FROM users
                WHERE LOWER(TRIM(email_address))
                    = LOWER(TRIM(?))
            """

            parameters = [email_address]

            if exclude_user_id is not None:

                query += " AND id != ?"

                parameters.append(
                    exclude_user_id
                )

            query += " LIMIT 1"

            email_match = connection.execute(
                query,
                parameters
            ).fetchone()

            if email_match is not None:

                return {
                    "field": "email_address",
                    "user": email_match
                }

        return None

    finally:

        connection.close()


# ========================================
# CREATE USER
# ========================================

def create_user(data):

    name = _clean_value(
        data.get("name")
    )

    if name is None:

        raise ValueError(
            "User name is required."
        )

    employee_id = _clean_value(
        data.get("employee_id")
    )

    email_address = _clean_value(
        data.get("email_address")
    )

    if email_address is not None:
        email_address = email_address.lower()

    duplicate = user_duplicate_exists(
        employee_id=employee_id,
        email_address=email_address
    )

    if duplicate is not None:

        if duplicate["field"] == "employee_id":

            raise ValueError(
                "Employee ID already belongs "
                "to another user."
            )

        raise ValueError(
            "Email address already belongs "
            "to another user."
        )

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO users (
                employee_id,
                name,
                email_address,
                facility,
                function,
                position,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                employee_id,
                name,
                email_address,

                _clean_value(
                    data.get("facility")
                ),

                _clean_value(
                    data.get("function")
                ),

                _clean_value(
                    data.get("position")
                ),

                _normalize_user_status(
                    data.get("status")
                )
            )
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ========================================
# UPDATE USER
# ========================================

def update_user(user_id, data):

    existing_user = get_user_by_id(
        user_id
    )

    if existing_user is None:

        raise ValueError(
            f"User with ID {user_id} "
            "was not found."
        )

    name = _clean_value(
        data.get("name")
    )

    if name is None:

        raise ValueError(
            "User name is required."
        )

    employee_id = _clean_value(
        data.get("employee_id")
    )

    email_address = _clean_value(
        data.get("email_address")
    )

    if email_address is not None:
        email_address = email_address.lower()

    duplicate = user_duplicate_exists(
        employee_id=employee_id,
        email_address=email_address,
        exclude_user_id=user_id
    )

    if duplicate is not None:

        if duplicate["field"] == "employee_id":

            raise ValueError(
                "Employee ID already belongs "
                "to another user."
            )

        raise ValueError(
            "Email address already belongs "
            "to another user."
        )

    connection = get_connection()

    try:

        connection.execute(
            """
            UPDATE users
            SET
                employee_id = ?,
                name = ?,
                email_address = ?,
                facility = ?,
                function = ?,
                position = ?,
                status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                employee_id,
                name,
                email_address,

                _clean_value(
                    data.get("facility")
                ),

                _clean_value(
                    data.get("function")
                ),

                _clean_value(
                    data.get("position")
                ),

                _normalize_user_status(
                    data.get("status")
                ),

                user_id
            )
        )

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

    return get_user_by_id(
        user_id
    )


# ========================================
# UPDATE USER STATUS
# ========================================

def update_user_status(user_id, status):

    existing_user = get_user_by_id(
        user_id
    )

    if existing_user is None:

        raise ValueError(
            f"User with ID {user_id} "
            "was not found."
        )

    normalized_status = (
        _normalize_user_status(status)
    )

    connection = get_connection()

    try:

        connection.execute(
            """
            UPDATE users
            SET
                status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                normalized_status,
                user_id
            )
        )

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

    return get_user_by_id(
        user_id
    )


# ========================================
# DELETE USER
# ========================================

def delete_user(user_id):

    existing_user = get_user_by_id(
        user_id
    )

    if existing_user is None:
        return None

    connection = get_connection()

    try:

        connection.execute(
            """
            DELETE FROM users
            WHERE id = ?
            """,
            (user_id,)
        )

        connection.commit()

        return existing_user

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ========================================
# SEARCH USERS
# ========================================

def search_users(
    search="",
    facility="",
    function="",
    status=""
):

    search = _clean_text(search)

    facility = _clean_text(facility)

    function = _clean_text(function)

    status = _clean_text(
        status
    ).upper()

    conditions = []

    parameters = []

    if search:

        search_value = f"%{search}%"

        conditions.append(
            """
            (
                name LIKE ?
                OR employee_id LIKE ?
                OR email_address LIKE ?
                OR position LIKE ?
            )
            """
        )

        parameters.extend([
            search_value,
            search_value,
            search_value,
            search_value
        ])

    if facility:

        conditions.append(
            """
            UPPER(TRIM(facility))
                = UPPER(TRIM(?))
            """
        )

        parameters.append(facility)

    if function:

        conditions.append(
            """
            UPPER(TRIM(function))
                = UPPER(TRIM(?))
            """
        )

        parameters.append(function)

    if status:

        conditions.append(
            """
            UPPER(TRIM(status))
                = UPPER(TRIM(?))
            """
        )

        parameters.append(status)

    where_clause = ""

    if conditions:

        where_clause = (
            "WHERE "
            + " AND ".join(conditions)
        )

    query = f"""
        SELECT *
        FROM users

        {where_clause}

        ORDER BY
            CASE
                WHEN status = 'ACTIVE'
                THEN 0
                ELSE 1
            END,

            name COLLATE NOCASE ASC,
            id DESC
    """

    connection = get_connection()

    try:

        return connection.execute(
            query,
            parameters
        ).fetchall()

    finally:

        connection.close()


# ========================================
# GET USER COUNTS
# ========================================

def get_user_counts():

    connection = get_connection()

    try:

        counts = connection.execute(
            """
            SELECT
                COUNT(*) AS total,

                SUM(
                    CASE
                        WHEN status = 'ACTIVE'
                        THEN 1
                        ELSE 0
                    END
                ) AS active,

                SUM(
                    CASE
                        WHEN status = 'INACTIVE'
                        THEN 1
                        ELSE 0
                    END
                ) AS inactive

            FROM users
            """
        ).fetchone()

        return {
            "total":
                counts["total"] or 0,

            "active":
                counts["active"] or 0,

            "inactive":
                counts["inactive"] or 0
        }

    finally:

        connection.close()


# ========================================
# GET USERS BY FACILITY
# ========================================

def get_users_by_facility():

    connection = get_connection()

    try:

        return connection.execute(
            """
            SELECT
                COALESCE(
                    NULLIF(
                        TRIM(facility),
                        ''
                    ),
                    'Unassigned'
                ) AS facility,

                COUNT(*) AS total

            FROM users

            GROUP BY
                COALESCE(
                    NULLIF(
                        TRIM(facility),
                        ''
                    ),
                    'Unassigned'
                )

            ORDER BY
                total DESC,
                facility ASC
            """
        ).fetchall()

    finally:

        connection.close()