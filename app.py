import json
import os
import sqlite3

from datetime import date, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from openpyxl import load_workbook

from fastapi import (
    FastAPI,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile
)

from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    RedirectResponse
)

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import (
    # Initialization
    init_db,

    # Dashboard
    get_asset_counts,
    get_assets_by_facility,
    get_assets_by_status,
    get_upcoming_eol,
    get_recent_activity,

    # Assets
    get_assets_by_type,
    get_archived_assets,
    get_asset_by_id,
    create_asset,
    update_asset,
    archive_asset,
    restore_asset,

    # Audit
    get_audit_log,
    get_asset_history,

    # Accessories
    get_accessories_by_asset,
    add_accessory,
    delete_accessory,

    # Desktop users
    add_desktop_user,
    get_desktop_users,
    delete_desktop_user,

    # Attachments
    get_attachments_by_asset,
    get_attachment_by_id,
    create_attachment,
    delete_attachment_record,

    # User directory
    get_users,
    get_user_by_id,
    create_user,
    update_user,
    delete_user,
    get_user_counts
)


# ========================================
# APPLICATION
# ========================================

app = FastAPI(
    title="DHL AssetTrack"
)

templates = Jinja2Templates(
    directory="templates"
)

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# ========================================
# STORAGE CONFIGURATION
# ========================================

BASE_DIR = Path(__file__).resolve().parent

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


# ========================================
# ASSET DOCUMENT CONFIGURATION
# ========================================

UPLOAD_ROOT = (
    Path(__file__).parent
    / "uploads"
    / "assets"
)

UPLOAD_ROOT.mkdir(
    parents=True,
    exist_ok=True
)

ALLOWED_DOCUMENT_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".png",
    ".jpg",
    ".jpeg"
}

MAX_DOCUMENT_SIZE = (
    10
    * 1024
    * 1024
)


# ========================================
# EXCEL IMPORT CONFIGURATION
# ========================================

IMPORT_ROOT = (
    DATA_DIR
    / "uploads"
    / "imports"
)

IMPORT_ROOT.mkdir(
    parents=True,
    exist_ok=True
)

ALLOWED_IMPORT_EXTENSIONS = {
    ".xlsx"
}

MAX_IMPORT_SIZE = (
    10
    * 1024
    * 1024
)

IMPORT_TOKEN_LIFETIME_MINUTES = 60

IMPORT_PREVIEW_LIMIT = 50


IMPORT_HEADERS = {
    "serial_number": "Serial Number",
    "status": "Status",
    "facility": "Facility",
    "function": "Function",
    "model": "Model",
    "computer_name": "Computer Name",
    "po_number": "PO Number",
    "acquisition_date": "Acquisition Date",
    "eol_date": "EOL Date",
    "ad": "AD",
    "comments": "Comments",
    "remarks": "Remarks"
}


VALID_STATUSES = {
    "ACTIVE": "Active",
    "BUFFER UNIT": "Buffer Unit",
    "FOR DEPLOYMENT": "For Deployment",
    "INACTIVE": "Inactive"
}


VALID_FACILITIES = {
    "CO",
    "DXM",
    "DXO",
    "DXS",
    "DML",
    "CKF",
    "FSB",
    "DXC",
    "CEB",
    "GTW"
}


VALID_FUNCTIONS = {
    "IT": "IT",
    "COMMERCIAL": "Commercial",
    "OPERATIONS": "Operations",
    "CS": "CS",
    "FC": "FC",
    "HR": "HR"
}


# ========================================
# INITIALIZE DATABASE
# ========================================

init_db()


# ========================================
# GENERAL HELPERS
# ========================================

def clean_text(value):

    if value is None:
        return ""

    return str(value).strip()


def normalize_email(value):

    return clean_text(value).lower()


def asset_detail_url(asset):

    asset_type = clean_text(
        asset["asset_type"]
    ).upper()

    if asset_type == "DESKTOP":
        return f"/desktops/{asset['id']}"

    return f"/laptops/{asset['id']}"


def validate_asset_type(
    asset_id,
    expected_type
):

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        raise HTTPException(
            status_code=404,
            detail=(
                f"{expected_type.title()} "
                "not found"
            )
        )

    actual_type = clean_text(
        asset["asset_type"]
    ).upper()

    if actual_type != expected_type.upper():

        raise HTTPException(
            status_code=400,
            detail=(
                "Asset is not a "
                f"{expected_type.lower()}"
            )
        )

    return asset


def create_asset_with_duplicate_check(
    data
):

    try:

        return create_asset(data)

    except sqlite3.IntegrityError as error:

        if (
            "assets.serial_number"
            in str(error)
        ):

            raise HTTPException(
                status_code=409,
                detail=(
                    "Serial number already "
                    "exists."
                )
            )

        raise


def update_asset_with_duplicate_check(
    asset_id,
    data
):

    try:

        update_asset(
            asset_id,
            data
        )

    except sqlite3.IntegrityError as error:

        if (
            "assets.serial_number"
            in str(error)
        ):

            raise HTTPException(
                status_code=409,
                detail=(
                    "Serial number already "
                    "belongs to another asset."
                )
            )

        raise


def empty_asset_accessories():

    return {
        "laptop_charger": "",
        "monitor": "",
        "keyboard": "",
        "mouse": "",
        "docking_station": "",
        "docking_station_charger": "",
        "type_c_rj45": ""
    }


# ========================================
# DOCUMENT HELPER
# ========================================

async def save_document_for_asset(
    asset,
    document_type,
    notes,
    attachment
):

    original_filename = Path(
        attachment.filename
        or ""
    ).name

    if not original_filename:

        raise HTTPException(
            status_code=400,
            detail="No file selected"
        )

    extension = Path(
        original_filename
    ).suffix.lower()

    if extension not in ALLOWED_DOCUMENT_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file type. "
                "Allowed file types are PDF, "
                "DOCX, XLSX, PNG, JPG and JPEG."
            )
        )

    file_content = await attachment.read()

    if not file_content:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(file_content) > MAX_DOCUMENT_SIZE:

        raise HTTPException(
            status_code=400,
            detail="File exceeds the 10 MB limit"
        )

    asset_id = asset["id"]

    asset_directory = (
        UPLOAD_ROOT
        / str(asset_id)
    )

    asset_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    stored_filename = (
        f"{uuid4().hex}_{original_filename}"
    )

    saved_file = (
        asset_directory
        / stored_filename
    )

    saved_file.write_bytes(
        file_content
    )

    try:

        create_attachment(
            asset_id=asset_id,
            document_type=(
                clean_text(document_type)
                or "Other"
            ),
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_path=str(saved_file),
            content_type=(
                attachment.content_type
                or "application/octet-stream"
            ),
            file_size=len(file_content),
            notes=clean_text(notes)
        )

    except Exception:

        if saved_file.exists():
            saved_file.unlink()

        raise


# ========================================
# IMPORT HELPERS
# ========================================

def normalize_import_header(value):

    if value is None:
        return ""

    normalized = (
        str(value)
        .strip()
        .lower()
        .replace("_", " ")
        .replace("-", " ")
    )

    normalized = " ".join(
        normalized.split()
    )

    aliases = {
        "serial number": "serial_number",
        "serial no": "serial_number",
        "serial no.": "serial_number",
        "serial": "serial_number",

        "status": "status",

        "facility": "facility",
        "location": "facility",

        "function": "function",
        "department": "function",

        "model": "model",
        "device model": "model",

        "computer name": "computer_name",
        "hostname": "computer_name",
        "host name": "computer_name",

        "po number": "po_number",
        "po no": "po_number",
        "po no.": "po_number",
        "purchase order": "po_number",

        "acquisition date":
            "acquisition_date",

        "acquired date":
            "acquisition_date",

        "date acquired":
            "acquisition_date",

        "eol date": "eol_date",
        "end of life": "eol_date",
        "end of life date": "eol_date",

        "ad": "ad",
        "active directory": "ad",

        "comments": "comments",
        "comment": "comments",

        "remarks": "remarks",
        "remark": "remarks"
    }

    return aliases.get(
        normalized,
        normalized.replace(" ", "_")
    )


def normalize_import_value(value):

    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if (
        isinstance(value, float)
        and value.is_integer()
    ):
        return str(int(value))

    return str(value).strip()


def normalize_import_date(value):

    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    text_value = clean_text(value)

    if not text_value:
        return ""

    formats = (
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%m/%d/%y",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d"
    )

    for date_format in formats:

        try:

            parsed_date = datetime.strptime(
                text_value,
                date_format
            )

            return parsed_date.date().isoformat()

        except ValueError:

            continue

    raise ValueError(
        "Date must use YYYY-MM-DD "
        "or a valid Excel date."
    )


def get_existing_serial_numbers():

    serial_numbers = set()

    asset_groups = (
        get_assets_by_type("LAPTOP"),
        get_assets_by_type("DESKTOP"),
        get_archived_assets()
    )

    for asset_group in asset_groups:

        for asset in asset_group:

            serial_number = clean_text(
                asset["serial_number"]
            ).upper()

            if serial_number:
                serial_numbers.add(
                    serial_number
                )

    return serial_numbers


def cleanup_expired_imports():

    expiration_time = (
        datetime.now()
        - timedelta(
            minutes=(
                IMPORT_TOKEN_LIFETIME_MINUTES
            )
        )
    )

    if not IMPORT_ROOT.exists():
        return

    for file_path in IMPORT_ROOT.iterdir():

        if not file_path.is_file():
            continue

        modified_time = datetime.fromtimestamp(
            file_path.stat().st_mtime
        )

        if modified_time >= expiration_time:
            continue

        try:
            file_path.unlink()
        except OSError:
            pass


def get_import_paths(import_token):

    token = clean_text(
        import_token
    )

    safe_token = "".join(
        character
        for character in token
        if (
            character.isalnum()
            or character in {"-", "_"}
        )
    )

    if (
        not token
        or safe_token != token
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid import token"
        )

    workbook_path = (
        IMPORT_ROOT
        / f"{safe_token}.xlsx"
    )

    metadata_path = (
        IMPORT_ROOT
        / f"{safe_token}.json"
    )

    return (
        workbook_path,
        metadata_path
    )


def delete_import_files(
    workbook_path,
    metadata_path
):

    for file_path in (
        workbook_path,
        metadata_path
    ):

        try:

            if file_path.exists():
                file_path.unlink()

        except OSError:

            pass


def read_import_metadata(import_token):

    workbook_path, metadata_path = (
        get_import_paths(import_token)
    )

    if (
        not workbook_path.exists()
        or not metadata_path.exists()
    ):

        raise HTTPException(
            status_code=404,
            detail=(
                "Import preview has expired "
                "or could not be found."
            )
        )

    try:

        metadata = json.loads(
            metadata_path.read_text(
                encoding="utf-8"
            )
        )

    except (
        json.JSONDecodeError,
        OSError
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid import metadata"
        )

    return (
        workbook_path,
        metadata_path,
        metadata
    )


def validate_import_workbook(
    workbook_path,
    asset_type,
    skip_duplicates=True,
    skip_blank_rows=True,
    preview_limit=IMPORT_PREVIEW_LIMIT
):

    asset_type = clean_text(
        asset_type
    ).upper()

    if asset_type not in {
        "LAPTOP",
        "DESKTOP"
    }:

        raise HTTPException(
            status_code=400,
            detail="Invalid asset type"
        )

    try:

        workbook = load_workbook(
            workbook_path,
            read_only=True,
            data_only=True
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded file is not "
                "a valid XLSX workbook."
            )
        )

    try:

        if not workbook.worksheets:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Workbook contains "
                    "no worksheets."
                )
            )

        worksheet = workbook.worksheets[0]

        header_map = {}

        for column_index, cell in enumerate(
            worksheet[1],
            start=1
        ):

            header = normalize_import_header(
                cell.value
            )

            if header:
                header_map[header] = (
                    column_index
                )

        if "serial_number" not in header_map:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Workbook must contain a "
                    "Serial Number column."
                )
            )

        existing_serials = (
            get_existing_serial_numbers()
        )

        workbook_serials = set()

        preview_rows = []
        valid_rows = []
        errors = []

        valid_count = 0
        duplicate_count = 0
        invalid_count = 0
        blank_count = 0
        processed_count = 0

        for row_number in range(
            2,
            worksheet.max_row + 1
        ):

            raw_values = [
                worksheet.cell(
                    row=row_number,
                    column=column_number
                ).value
                for column_number in range(
                    1,
                    worksheet.max_column + 1
                )
            ]

            is_blank = all(
                value is None
                or clean_text(value) == ""
                for value in raw_values
            )

            if is_blank:

                blank_count += 1

                if not skip_blank_rows:

                    errors.append({
                        "row": row_number,
                        "message":
                            "The row is completely blank."
                    })

                continue

            processed_count += 1

            row_data = {
                "row_number": row_number
            }

            for field_name in IMPORT_HEADERS:

                column_number = header_map.get(
                    field_name
                )

                if column_number is None:

                    row_data[field_name] = ""

                    continue

                cell_value = worksheet.cell(
                    row=row_number,
                    column=column_number
                ).value

                row_data[field_name] = (
                    normalize_import_value(
                        cell_value
                    )
                )

            row_errors = []

            serial_number = clean_text(
                row_data["serial_number"]
            )

            row_data["serial_number"] = (
                serial_number
            )

            normalized_serial = (
                serial_number.upper()
            )

            if not serial_number:

                row_errors.append(
                    "Serial Number is required."
                )

            status = clean_text(
                row_data["status"]
            ).upper()

            if status:

                if status not in VALID_STATUSES:

                    row_errors.append(
                        "Status must be Active, "
                        "Buffer Unit, For Deployment, "
                        "or Inactive."
                    )

                else:

                    row_data["status"] = (
                        VALID_STATUSES[status]
                    )

            facility = clean_text(
                row_data["facility"]
            ).upper()

            if facility:

                if facility not in VALID_FACILITIES:

                    row_errors.append(
                        "Facility is not recognized."
                    )

                else:

                    row_data["facility"] = (
                        facility
                    )

            function_value = clean_text(
                row_data["function"]
            ).upper()

            if function_value:

                if (
                    function_value
                    not in VALID_FUNCTIONS
                ):

                    row_errors.append(
                        "Function is not recognized."
                    )

                else:

                    row_data["function"] = (
                        VALID_FUNCTIONS[
                            function_value
                        ]
                    )

            date_fields = (
                (
                    "acquisition_date",
                    "Acquisition Date"
                ),
                (
                    "eol_date",
                    "EOL Date"
                )
            )

            for field_name, label in date_fields:

                column_number = header_map.get(
                    field_name
                )

                if column_number is None:
                    continue

                original_value = worksheet.cell(
                    row=row_number,
                    column=column_number
                ).value

                if (
                    original_value is None
                    or clean_text(
                        original_value
                    ) == ""
                ):
                    continue

                try:

                    row_data[field_name] = (
                        normalize_import_date(
                            original_value
                        )
                    )

                except ValueError as error:

                    row_errors.append(
                        f"{label}: {error}"
                    )

            duplicate = bool(
                normalized_serial
            ) and (
                normalized_serial
                in existing_serials
                or normalized_serial
                in workbook_serials
            )

            if normalized_serial:

                workbook_serials.add(
                    normalized_serial
                )

            if row_errors:

                row_data["validation"] = (
                    "INVALID"
                )

                invalid_count += 1

                for message in row_errors:

                    errors.append({
                        "row": row_number,
                        "message": message
                    })

            elif duplicate:

                row_data["validation"] = (
                    "DUPLICATE"
                )

                duplicate_count += 1

                if not skip_duplicates:

                    errors.append({
                        "row": row_number,
                        "message": (
                            "Serial Number "
                            "already exists."
                        )
                    })

            else:

                row_data["validation"] = (
                    "VALID"
                )

                valid_count += 1

                valid_rows.append(
                    row_data.copy()
                )

            if len(preview_rows) < preview_limit:

                preview_rows.append(
                    row_data.copy()
                )

        return {
            "asset_type": asset_type,
            "total_rows": processed_count,
            "valid_count": valid_count,
            "duplicate_count":
                duplicate_count,
            "invalid_count": invalid_count,
            "blank_count": blank_count,
            "rows": preview_rows,
            "valid_rows": valid_rows,
            "errors": errors[:100]
        }

    finally:

        workbook.close()


def build_import_asset_data(
    row,
    asset_type
):

    data = {
        "asset_type": asset_type,
        "status":
            clean_text(row.get("status")),
        "name": "",
        "email_address": "",
        "facility":
            clean_text(row.get("facility")),
        "function":
            clean_text(row.get("function")),
        "model":
            clean_text(row.get("model")),
        "serial_number":
            clean_text(
                row.get("serial_number")
            ),
        "computer_name":
            clean_text(
                row.get("computer_name")
            ),
        "part_of": "",
        "po_number":
            clean_text(row.get("po_number")),
        "acquisition_date":
            clean_text(
                row.get("acquisition_date")
            ),
        "eol_date":
            clean_text(row.get("eol_date")),
        "comments":
            clean_text(row.get("comments")),
        "previous_assignee": "",
        "remarks":
            clean_text(row.get("remarks")),
        "ad":
            clean_text(row.get("ad"))
    }

    data.update(
        empty_asset_accessories()
    )

    return data

# ========================================
# LOGIN
# ========================================

@app.get("/")
def login_page(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@app.post("/login")
def login():

    # Temporary login behavior.
    # Add real authentication later.

    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )


# ========================================
# DASHBOARD
# ========================================

@app.get("/dashboard")
def dashboard(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "counts":
                get_asset_counts(),

            "facilities":
                get_assets_by_facility(),

            "statuses":
                get_assets_by_status(),

            "upcoming_eol":
                get_upcoming_eol(),

            "recent_activity":
                get_recent_activity(5)
        }
    )

# ========================================
# INVENTORY PAGES
# ========================================

@app.get("/laptops")
def laptops(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="laptops.html",
        context={
            "assets":
                get_assets_by_type(
                    "LAPTOP"
                )
        }
    )


@app.get("/desktops")
def desktops(request: Request):

    assets = []

    for row in get_assets_by_type(
        "DESKTOP"
    ):

        asset = dict(row)

        asset["users"] = [
            dict(user)
            for user in get_desktop_users(
                row["id"]
            )
        ]

        asset["accessories"] = [
            dict(accessory)
            for accessory
            in get_accessories_by_asset(
                row["id"]
            )
        ]

        assets.append(asset)

    return templates.TemplateResponse(
        request=request,
        name="desktops.html",
        context={
            "assets": assets
        }
    )


# ========================================
# USER DIRECTORY
# ========================================

@app.get("/users")
def users_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "users": get_users(),
            "counts": get_user_counts()
        }
    )


@app.post("/users/add")
def add_user(
    employee_id: str = Form(""),
    name: str = Form(...),
    email_address: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    position: str = Form(""),
    status: str = Form("ACTIVE")
):

    try:

        create_user({
            "employee_id":
                clean_text(employee_id),
            "name":
                clean_text(name),
            "email_address":
                normalize_email(
                    email_address
                ),
            "facility":
                clean_text(facility),
            "function":
                clean_text(function),
            "position":
                clean_text(position),
            "status":
                clean_text(status)
        })

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return RedirectResponse(
        url="/users",
        status_code=303
    )


@app.post("/users/{user_id}/edit")
def edit_user(
    user_id: int,
    employee_id: str = Form(""),
    name: str = Form(...),
    email_address: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    position: str = Form(""),
    status: str = Form("ACTIVE")
):

    if get_user_by_id(user_id) is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    try:

        update_user(
            user_id,
            {
                "employee_id":
                    clean_text(employee_id),
                "name":
                    clean_text(name),
                "email_address":
                    normalize_email(
                        email_address
                    ),
                "facility":
                    clean_text(facility),
                "function":
                    clean_text(function),
                "position":
                    clean_text(position),
                "status":
                    clean_text(status)
            }
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    return RedirectResponse(
        url="/users",
        status_code=303
    )


@app.post("/users/{user_id}/delete")
def remove_user(user_id: int):

    removed_user = delete_user(
        user_id
    )

    if removed_user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return RedirectResponse(
        url="/users",
        status_code=303
    )


# ========================================
# EXCEL IMPORT
# ========================================

@app.get("/import")
def import_inventory(request: Request):

    cleanup_expired_imports()

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={
            "import_preview": None,
            "import_result": None
        }
    )


@app.post("/import/preview")
async def preview_inventory_import(
    request: Request,
    asset_type: str = Form(...),
    skip_duplicates: str = Form(""),
    skip_blank_rows: str = Form(""),
    inventory_file: UploadFile = File(...)
):

    cleanup_expired_imports()

    asset_type = clean_text(
        asset_type
    ).upper()

    if asset_type not in {
        "LAPTOP",
        "DESKTOP"
    }:

        raise HTTPException(
            status_code=400,
            detail=(
                "Asset type must be "
                "Laptop or Desktop."
            )
        )

    original_filename = Path(
        inventory_file.filename
        or ""
    ).name

    if not original_filename:

        raise HTTPException(
            status_code=400,
            detail="No Excel file selected"
        )

    extension = Path(
        original_filename
    ).suffix.lower()

    if extension not in ALLOWED_IMPORT_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only XLSX files "
                "can be imported."
            )
        )

    content = await inventory_file.read()

    if not content:

        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded workbook "
                "is empty."
            )
        )

    if len(content) > MAX_IMPORT_SIZE:

        raise HTTPException(
            status_code=400,
            detail=(
                "The workbook exceeds "
                "the 10 MB limit."
            )
        )

    import_token = uuid4().hex

    workbook_path, metadata_path = (
        get_import_paths(import_token)
    )

    workbook_path.write_bytes(content)

    metadata = {
        "asset_type": asset_type,
        "skip_duplicates":
            skip_duplicates == "true",
        "skip_blank_rows":
            skip_blank_rows == "true",
        "original_filename":
            original_filename,
        "created_at":
            datetime.now().isoformat()
    }

    metadata_path.write_text(
        json.dumps(
            metadata,
            indent=2
        ),
        encoding="utf-8"
    )

    try:

        preview = validate_import_workbook(
            workbook_path=workbook_path,
            asset_type=asset_type,
            skip_duplicates=metadata[
                "skip_duplicates"
            ],
            skip_blank_rows=metadata[
                "skip_blank_rows"
            ]
        )

    except Exception:

        delete_import_files(
            workbook_path,
            metadata_path
        )

        raise

    preview["import_token"] = (
        import_token
    )

    preview["original_filename"] = (
        original_filename
    )

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={
            "import_preview": preview,
            "import_result": None
        }
    )


@app.post("/import/confirm")
def confirm_inventory_import(
    request: Request,
    import_token: str = Form(...)
):

    cleanup_expired_imports()

    (
        workbook_path,
        metadata_path,
        metadata
    ) = read_import_metadata(
        import_token
    )

    asset_type = clean_text(
        metadata.get("asset_type")
    ).upper()

    result = {
        "asset_type": asset_type,
        "imported": 0,
        "duplicates": 0,
        "skipped": 0,
        "failed": 0,
        "errors": [],
        "original_filename":
            metadata.get(
                "original_filename",
                ""
            )
    }

    try:

        validation = validate_import_workbook(
            workbook_path=workbook_path,
            asset_type=asset_type,
            skip_duplicates=True,
            skip_blank_rows=True,
            preview_limit=0
        )

        result["duplicates"] = (
            validation["duplicate_count"]
        )

        result["skipped"] = (
            validation["blank_count"]
        )

        result["failed"] = (
            validation["invalid_count"]
        )

        result["errors"] = list(
            validation["errors"]
        )

        for row in validation[
            "valid_rows"
        ]:

            try:

                create_asset(
                    build_import_asset_data(
                        row,
                        asset_type
                    )
                )

                result["imported"] += 1

            except sqlite3.IntegrityError:

                result["duplicates"] += 1

                result["errors"].append({
                    "row":
                        row["row_number"],
                    "message": (
                        "Serial Number became "
                        "a duplicate before the "
                        "import completed."
                    )
                })

            except Exception as error:

                result["failed"] += 1

                result["errors"].append({
                    "row":
                        row["row_number"],
                    "message": (
                        "The record could not "
                        f"be imported: {error}"
                    )
                })

        result["errors"] = (
            result["errors"][:100]
        )

    finally:

        delete_import_files(
            workbook_path,
            metadata_path
        )

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={
            "import_preview": None,
            "import_result": result
        }
    )


# ========================================
# REPORTS, AUDIT AND ARCHIVE
# ========================================

# ========================================
# REPORTS
# ========================================

@app.get("/reports")
def reports(request: Request):

    laptops = get_assets_by_type(
        "LAPTOP"
    )

    desktops = get_assets_by_type(
        "DESKTOP"
    )

    archived = get_archived_assets()

    counts = get_asset_counts()

    facilities = get_assets_by_facility()

    statuses = get_assets_by_status()

    upcoming_eol = get_upcoming_eol(
        20
    )


    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={
            "counts": counts,
            "facilities": facilities,
            "statuses": statuses,
            "upcoming_eol": upcoming_eol,
            "laptops": laptops,
            "desktops": desktops,
            "archived": archived,
            "archived_count": len(
                archived
            )
        }
    )


@app.get("/audit-log")
def audit_log_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="audit_log.html",
        context={
            "activities":
                get_audit_log()
        }
    )


@app.get("/archived-assets")
def archived_assets(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="archive.html",
        context={
            "assets":
                get_archived_assets()
        }
    )


@app.post("/assets/{asset_id}/restore")
def restore_archived_asset(asset_id: int):

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    restore_asset(asset_id)

    return RedirectResponse(
        url="/archived-assets",
        status_code=303
    )


# ========================================
# LAPTOP CRUD
# ========================================

@app.get(
    "/laptops/add",
    response_class=HTMLResponse
)
async def add_laptop_page(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="add_laptop.html",
        context={}
    )


@app.post("/laptops/add")
async def add_laptop(
    status: str = Form(""),
    name: str = Form(""),
    email_address: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    model: str = Form(""),
    serial_number: str = Form(...),
    computer_name: str = Form(""),
    part_of: str = Form(""),
    po_number: str = Form(""),
    acquisition_date: str = Form(""),
    eol_date: str = Form(""),
    laptop_charger: str = Form(""),
    monitor: str = Form(""),
    keyboard: str = Form(""),
    mouse: str = Form(""),
    docking_station: str = Form(""),
    docking_station_charger: str = Form(""),
    type_c_rj45: str = Form(""),
    comments: str = Form(""),
    previous_assignee: str = Form(""),
    remarks: str = Form(""),
    ad: str = Form("")
):

    serial_number = clean_text(
        serial_number
    )

    if not serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )

    create_asset_with_duplicate_check({
        "asset_type": "LAPTOP",
        "status": clean_text(status),
        "name": clean_text(name),
        "email_address":
            normalize_email(email_address),
        "facility": clean_text(facility),
        "function": clean_text(function),
        "model": clean_text(model),
        "serial_number": serial_number,
        "computer_name":
            clean_text(computer_name),
        "part_of": clean_text(part_of),
        "po_number": clean_text(po_number),
        "acquisition_date":
            clean_text(acquisition_date),
        "eol_date": clean_text(eol_date),
        "laptop_charger":
            clean_text(laptop_charger),
        "monitor": clean_text(monitor),
        "keyboard": clean_text(keyboard),
        "mouse": clean_text(mouse),
        "docking_station":
            clean_text(docking_station),
        "docking_station_charger":
            clean_text(
                docking_station_charger
            ),
        "type_c_rj45":
            clean_text(type_c_rj45),
        "comments": clean_text(comments),
        "previous_assignee":
            clean_text(previous_assignee),
        "remarks": clean_text(remarks),
        "ad": clean_text(ad)
    })

    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


@app.post("/laptops/{asset_id}/edit")
async def edit_laptop(
    asset_id: int,
    status: str = Form(""),
    name: str = Form(""),
    email_address: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    model: str = Form(""),
    serial_number: str = Form(...),
    computer_name: str = Form(""),
    part_of: str = Form(""),
    po_number: str = Form(""),
    acquisition_date: str = Form(""),
    eol_date: str = Form(""),
    laptop_charger: str = Form(""),
    monitor: str = Form(""),
    keyboard: str = Form(""),
    mouse: str = Form(""),
    docking_station: str = Form(""),
    docking_station_charger: str = Form(""),
    type_c_rj45: str = Form(""),
    comments: str = Form(""),
    previous_assignee: str = Form(""),
    remarks: str = Form(""),
    ad: str = Form("")
):

    validate_asset_type(
        asset_id,
        "LAPTOP"
    )

    serial_number = clean_text(
        serial_number
    )

    if not serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )

    update_asset_with_duplicate_check(
        asset_id,
        {
            "status": clean_text(status),
            "name": clean_text(name),
            "email_address":
                normalize_email(
                    email_address
                ),
            "facility":
                clean_text(facility),
            "function":
                clean_text(function),
            "model":
                clean_text(model),
            "serial_number":
                serial_number,
            "computer_name":
                clean_text(computer_name),
            "part_of":
                clean_text(part_of),
            "po_number":
                clean_text(po_number),
            "acquisition_date":
                clean_text(
                    acquisition_date
                ),
            "eol_date":
                clean_text(eol_date),
            "laptop_charger":
                clean_text(
                    laptop_charger
                ),
            "monitor":
                clean_text(monitor),
            "keyboard":
                clean_text(keyboard),
            "mouse":
                clean_text(mouse),
            "docking_station":
                clean_text(
                    docking_station
                ),
            "docking_station_charger":
                clean_text(
                    docking_station_charger
                ),
            "type_c_rj45":
                clean_text(type_c_rj45),
            "comments":
                clean_text(comments),
            "previous_assignee":
                clean_text(
                    previous_assignee
                ),
            "remarks":
                clean_text(remarks),
            "ad":
                clean_text(ad)
        }
    )

    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


@app.post("/laptops/{asset_id}/archive")
def archive_laptop(asset_id: int):

    validate_asset_type(
        asset_id,
        "LAPTOP"
    )

    archive_asset(asset_id)

    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


@app.post(
    "/laptops/{asset_id}/accessories/add"
)
def add_laptop_accessory(
    asset_id: int,
    accessory_type: str = Form(...),
    serial_number: str = Form(""),
    remarks: str = Form("")
):

    validate_asset_type(
        asset_id,
        "LAPTOP"
    )

    accessory_type = clean_text(
        accessory_type
    )

    if not accessory_type:

        raise HTTPException(
            status_code=400,
            detail="Accessory type is required"
        )

    add_accessory(
        asset_id=asset_id,
        accessory_type=accessory_type,
        serial_number=clean_text(
            serial_number
        ),
        remarks=clean_text(remarks)
    )

    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=accessories"
        ),
        status_code=303
    )


@app.get("/laptops/{asset_id}")
def laptop_detail(
    request: Request,
    asset_id: int
):

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        return templates.TemplateResponse(
            request=request,
            name="laptop_detail.html",
            context={
                "asset": None,
                "accessories": [],
                "history": [],
                "attachments": []
            },
            status_code=404
        )

    if (
        clean_text(
            asset["asset_type"]
        ).upper()
        != "LAPTOP"
    ):

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )

    return templates.TemplateResponse(
        request=request,
        name="laptop_detail.html",
        context={
            "asset": asset,
            "accessories":
                get_accessories_by_asset(
                    asset_id
                ),
            "history":
                get_asset_history(
                    asset_id
                ),
            "attachments":
                get_attachments_by_asset(
                    asset_id
                )
        }
    )


# ========================================
# DESKTOP CRUD
# ========================================

@app.post("/desktops/add")
async def add_desktop(
    status: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    model: str = Form(""),
    serial_number: str = Form(...),
    computer_name: str = Form(""),
    po_number: str = Form(""),
    acquisition_date: str = Form(""),
    eol_date: str = Form(""),
    ad: str = Form(""),
    comments: str = Form(""),
    remarks: str = Form(""),

    desktop_user_name:
        list[str] = Form(default=[]),

    desktop_user_email:
        list[str] = Form(default=[]),

    desktop_accessory_type:
        list[str] = Form(default=[]),

    desktop_accessory_serial:
        list[str] = Form(default=[])
):

    serial_number = clean_text(
        serial_number
    )

    if not serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )

    data = {
        "asset_type": "DESKTOP",
        "status": clean_text(status),
        "name": "",
        "email_address": "",
        "facility": clean_text(facility),
        "function": clean_text(function),
        "model": clean_text(model),
        "serial_number": serial_number,
        "computer_name":
            clean_text(computer_name),
        "part_of": "",
        "po_number": clean_text(po_number),
        "acquisition_date":
            clean_text(acquisition_date),
        "eol_date": clean_text(eol_date),
        "comments": clean_text(comments),
        "previous_assignee": "",
        "remarks": clean_text(remarks),
        "ad": clean_text(ad)
    }

    data.update(
        empty_asset_accessories()
    )

    asset_id = (
        create_asset_with_duplicate_check(
            data
        )
    )

    for index, user_name in enumerate(
        desktop_user_name
    ):

        user_name = clean_text(
            user_name
        )

        if not user_name:
            continue

        email_address = ""

        if index < len(
            desktop_user_email
        ):

            email_address = normalize_email(
                desktop_user_email[index]
            )

        add_desktop_user(
            asset_id=asset_id,
            name=user_name,
            email_address=email_address
        )

    for index, accessory_type in enumerate(
        desktop_accessory_type
    ):

        accessory_type = clean_text(
            accessory_type
        )

        if not accessory_type:
            continue

        accessory_serial = ""

        if index < len(
            desktop_accessory_serial
        ):

            accessory_serial = clean_text(
                desktop_accessory_serial[
                    index
                ]
            )

        add_accessory(
            asset_id=asset_id,
            accessory_type=accessory_type,
            serial_number=accessory_serial,
            remarks=""
        )

    return RedirectResponse(
        url="/desktops",
        status_code=303
    )


@app.post("/desktops/{asset_id}/edit")
async def edit_desktop(
    asset_id: int,
    status: str = Form(""),
    facility: str = Form(""),
    function: str = Form(""),
    model: str = Form(""),
    serial_number: str = Form(...),
    computer_name: str = Form(""),
    po_number: str = Form(""),
    acquisition_date: str = Form(""),
    eol_date: str = Form(""),
    comments: str = Form(""),
    remarks: str = Form(""),
    ad: str = Form("")
):

    asset = validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    serial_number = clean_text(
        serial_number
    )

    if not serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )

    update_asset_with_duplicate_check(
        asset_id,
        {
            "status":
                clean_text(status),
            "name":
                clean_text(asset["name"]),
            "email_address":
                clean_text(
                    asset["email_address"]
                ),
            "facility":
                clean_text(facility),
            "function":
                clean_text(function),
            "model":
                clean_text(model),
            "serial_number":
                serial_number,
            "computer_name":
                clean_text(computer_name),
            "part_of": "",
            "po_number":
                clean_text(po_number),
            "acquisition_date":
                clean_text(
                    acquisition_date
                ),
            "eol_date":
                clean_text(eol_date),
            "laptop_charger":
                clean_text(
                    asset["laptop_charger"]
                ),
            "monitor":
                clean_text(asset["monitor"]),
            "keyboard":
                clean_text(
                    asset["keyboard"]
                ),
            "mouse":
                clean_text(asset["mouse"]),
            "docking_station":
                clean_text(
                    asset["docking_station"]
                ),
            "docking_station_charger":
                clean_text(
                    asset[
                        "docking_station_charger"
                    ]
                ),
            "type_c_rj45":
                clean_text(
                    asset["type_c_rj45"]
                ),
            "comments":
                clean_text(comments),
            "previous_assignee": "",
            "remarks":
                clean_text(remarks),
            "ad":
                clean_text(ad)
        }
    )

    return RedirectResponse(
        url="/desktops",
        status_code=303
    )


@app.post("/desktops/{asset_id}/archive")
def archive_desktop(asset_id: int):

    validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    archive_asset(asset_id)

    return RedirectResponse(
        url="/desktops",
        status_code=303
    )


@app.post(
    "/desktops/{asset_id}/users/add"
)
def add_user_to_desktop(
    asset_id: int,
    name: str = Form(...),
    email_address: str = Form("")
):

    validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    name = clean_text(name)

    if not name:

        raise HTTPException(
            status_code=400,
            detail="User name is required"
        )

    add_desktop_user(
        asset_id=asset_id,
        name=name,
        email_address=normalize_email(
            email_address
        )
    )

    return RedirectResponse(
        url=(
            f"/desktops/{asset_id}"
            "?tab=users"
        ),
        status_code=303
    )


@app.post(
    "/desktop-users/{user_id}/delete"
)
def remove_desktop_user(
    user_id: int,
    asset_id: int = Form(...)
):

    validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    delete_desktop_user(
        user_id
    )

    return RedirectResponse(
        url=(
            f"/desktops/{asset_id}"
            "?tab=users"
        ),
        status_code=303
    )


@app.post(
    "/desktops/{asset_id}/accessories/add"
)
def add_desktop_accessory(
    asset_id: int,
    accessory_type: str = Form(...),
    serial_number: str = Form(""),
    remarks: str = Form("")
):

    validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    accessory_type = clean_text(
        accessory_type
    )

    if not accessory_type:

        raise HTTPException(
            status_code=400,
            detail="Accessory type is required"
        )

    add_accessory(
        asset_id=asset_id,
        accessory_type=accessory_type,
        serial_number=clean_text(
            serial_number
        ),
        remarks=clean_text(remarks)
    )

    return RedirectResponse(
        url=(
            f"/desktops/{asset_id}"
            "?tab=accessories"
        ),
        status_code=303
    )


@app.get("/desktops/{asset_id}")
def desktop_detail(
    request: Request,
    asset_id: int
):

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        return templates.TemplateResponse(
            request=request,
            name="desktop_detail.html",
            context={
                "asset": None,
                "users": [],
                "accessories": [],
                "history": [],
                "attachments": []
            },
            status_code=404
        )

    if (
        clean_text(
            asset["asset_type"]
        ).upper()
        != "DESKTOP"
    ):

        raise HTTPException(
            status_code=400,
            detail="Asset is not a desktop"
        )

    return templates.TemplateResponse(
        request=request,
        name="desktop_detail.html",
        context={
            "asset": asset,
            "users":
                get_desktop_users(
                    asset_id
                ),
            "accessories":
                get_accessories_by_asset(
                    asset_id
                ),
            "history":
                get_asset_history(
                    asset_id
                ),
            "attachments":
                get_attachments_by_asset(
                    asset_id
                )
        }
    )


# ========================================
# SHARED ACCESSORY DELETE
# ========================================

@app.post(
    "/accessories/{accessory_id}/delete"
)
def remove_accessory(
    accessory_id: int,
    asset_id: int = Form(...)
):

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    delete_accessory(
        accessory_id
    )

    return RedirectResponse(
        url=(
            f"{asset_detail_url(asset)}"
            "?tab=accessories"
        ),
        status_code=303
    )


# ========================================
# DOCUMENT ROUTES
# ========================================

@app.post(
    "/laptops/{asset_id}/documents/add"
)
async def add_laptop_document(
    asset_id: int,
    document_type: str = Form(""),
    notes: str = Form(""),
    attachment: UploadFile = File(...)
):

    asset = validate_asset_type(
        asset_id,
        "LAPTOP"
    )

    await save_document_for_asset(
        asset=asset,
        document_type=document_type,
        notes=notes,
        attachment=attachment
    )

    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=documents"
        ),
        status_code=303
    )


@app.post(
    "/desktops/{asset_id}/documents/add"
)
async def add_desktop_document(
    asset_id: int,
    document_type: str = Form(""),
    notes: str = Form(""),
    attachment: UploadFile = File(...)
):

    asset = validate_asset_type(
        asset_id,
        "DESKTOP"
    )

    await save_document_for_asset(
        asset=asset,
        document_type=document_type,
        notes=notes,
        attachment=attachment
    )

    return RedirectResponse(
        url=(
            f"/desktops/{asset_id}"
            "?tab=documents"
        ),
        status_code=303
    )


@app.get(
    "/documents/{attachment_id}/view"
)
def view_document(
    attachment_id: int
):

    attachment = get_attachment_by_id(
        attachment_id
    )

    if attachment is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = Path(
        attachment["file_path"]
    )

    if not file_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Stored file not found"
        )

    return FileResponse(
        path=file_path,
        media_type=(
            attachment["content_type"]
            or "application/octet-stream"
        ),
        filename=attachment[
            "original_filename"
        ],
        content_disposition_type="inline"
    )


@app.get(
    "/documents/{attachment_id}/download"
)
def download_document(
    attachment_id: int
):

    attachment = get_attachment_by_id(
        attachment_id
    )

    if attachment is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = Path(
        attachment["file_path"]
    )

    if not file_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Stored file not found"
        )

    return FileResponse(
        path=file_path,
        media_type=(
            attachment["content_type"]
            or "application/octet-stream"
        ),
        filename=attachment[
            "original_filename"
        ]
    )


@app.post(
    "/documents/{attachment_id}/delete"
)
def remove_document(
    attachment_id: int,
    asset_id: int = Form(...)
):

    attachment = get_attachment_by_id(
        attachment_id
    )

    if attachment is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if attachment["asset_id"] != asset_id:

        raise HTTPException(
            status_code=400,
            detail=(
                "Document does not belong "
                "to this asset"
            )
        )

    asset = get_asset_by_id(
        asset_id
    )

    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    removed_attachment = (
        delete_attachment_record(
            attachment_id
        )
    )

    file_path = Path(
        removed_attachment["file_path"]
    )

    if file_path.exists():
        file_path.unlink()

    return RedirectResponse(
        url=(
            f"{asset_detail_url(asset)}"
            "?tab=documents"
        ),
        status_code=303
    )
    
# ========================================
# ASSETTRACK ASSISTANT
# ========================================

def get_assistant_assets():

    assets = []

    for asset_type in (
        "LAPTOP",
        "DESKTOP"
    ):

        for row in get_assets_by_type(
            asset_type
        ):

            assets.append(
                dict(row)
            )

    return assets


def assistant_asset_matches(
    asset,
    asset_type="",
    facility="",
    status=""
):

    if asset_type:

        current_type = clean_text(
            asset.get("asset_type")
        ).upper()

        if current_type != asset_type:
            return False


    if facility:

        current_facility = clean_text(
            asset.get("facility")
        ).upper()

        if current_facility != facility:
            return False


    if status:

        current_status = clean_text(
            asset.get("status")
        ).upper()

        if current_status != status:
            return False


    return True


def assistant_asset_summary(
    asset
):

    asset_type = clean_text(
        asset.get("asset_type")
    ).title()

    model = clean_text(
        asset.get("model")
    ) or "Unknown model"

    serial_number = clean_text(
        asset.get("serial_number")
    ) or "No serial number"

    facility = clean_text(
        asset.get("facility")
    ) or "No facility"

    status = clean_text(
        asset.get("status")
    ) or "No status"

    computer_name = clean_text(
        asset.get("computer_name")
    )

    assigned_user = clean_text(
        asset.get("name")
    )

    parts = [
        f"{asset_type}: {model}",
        f"Serial: {serial_number}",
        f"Facility: {facility}",
        f"Status: {status}"
    ]

    if computer_name:

        parts.append(
            f"Computer: {computer_name}"
        )

    if assigned_user:

        parts.append(
            f"Assigned to: {assigned_user}"
        )

    return " | ".join(parts)


def get_assistant_response(
    question
):

    question = clean_text(
        question
    )

    normalized_question = (
        question.lower()
    )

    if not question:

        return {
            "answer":
                "Please enter a question about "
                "the AssetTrack inventory."
        }


    assets = get_assistant_assets()


    # ========================================
    # DETECT ASSET TYPE
    # ========================================

    asset_type = ""

    if any(
        word in normalized_question
        for word in (
            "laptop",
            "laptops",
            "notebook",
            "notebooks"
        )
    ):

        asset_type = "LAPTOP"

    elif any(
        word in normalized_question
        for word in (
            "desktop",
            "desktops",
            "workstation",
            "workstations"
        )
    ):

        asset_type = "DESKTOP"


    # ========================================
    # DETECT FACILITY
    # ========================================

    facility = ""

    for facility_code in sorted(
        VALID_FACILITIES,
        key=len,
        reverse=True
    ):

        padded_question = (
            f" {normalized_question} "
        )

        padded_facility = (
            f" {facility_code.lower()} "
        )

        if padded_facility in padded_question:

            facility = facility_code

            break


    # ========================================
    # DETECT STATUS
    # ========================================

    status = ""

    status_keywords = {
        "buffer unit": "BUFFER UNIT",
        "buffer": "BUFFER UNIT",

        "for deployment":
            "FOR DEPLOYMENT",

        "deployment":
            "FOR DEPLOYMENT",

        "inactive": "INACTIVE",
        "active": "ACTIVE"
    }

    for keyword, status_value in (
        status_keywords.items()
    ):

        if keyword in normalized_question:

            status = status_value

            break


    # ========================================
    # USERS COUNT
    # ========================================

    if (
        "user" in normalized_question
        or "users" in normalized_question
        or "employee" in normalized_question
        or "employees" in normalized_question
    ) and any(
        phrase in normalized_question
        for phrase in (
            "how many",
            "count",
            "total",
            "number of"
        )
    ):

        counts = get_user_counts()

        return {
            "answer": (
                f"AssetTrack has "
                f"{counts['total']} registered users: "
                f"{counts['active']} active and "
                f"{counts['inactive']} inactive."
            ),
            "action_url": "/users",
            "action_label": "View Users"
        }


    # ========================================
    # INVENTORY BY FACILITY
    # ========================================

    if (
        "by facility"
        in normalized_question
        or "per facility"
        in normalized_question
        or "facility breakdown"
        in normalized_question
    ):

        facility_rows = (
            get_assets_by_facility()
        )

        if not facility_rows:

            return {
                "answer": (
                    "No facility information "
                    "is currently available."
                )
            }

        breakdown = []

        for row in facility_rows:

            breakdown.append(
                f"{row['facility']}: "
                f"{row['total']}"
            )

        return {
            "answer": (
                "Active inventory by facility: "
                + ", ".join(breakdown)
                + "."
            ),
            "action_url": "/reports",
            "action_label": "View Reports"
        }


    # ========================================
    # UPCOMING EOL
    # ========================================

    if any(
        phrase in normalized_question
        for phrase in (
            "nearing eol",
            "upcoming eol",
            "approaching eol",
            "end of life",
            "eol",
            "expiring"
        )
    ):

        eol_assets = get_upcoming_eol(
            10
        )

        if not eol_assets:

            return {
                "answer": (
                    "There are no active assets "
                    "with an upcoming EOL date."
                )
            }

        lines = []

        for asset in eol_assets[:5]:

            lines.append(
                (
                    f"{asset['asset_type'].title()} "
                    f"{asset['model'] or 'Unknown model'} "
                    f"({asset['serial_number'] or 'No serial'}) "
                    f"at {asset['facility'] or 'Unassigned'}, "
                    f"EOL {asset['eol_date']}."
                )
            )

        remaining = (
            len(eol_assets)
            - len(lines)
        )

        answer = (
            f"I found {len(eol_assets)} active "
            "assets with upcoming EOL dates. "
            + " ".join(lines)
        )

        if remaining > 0:

            answer += (
                f" There are {remaining} "
                "additional results."
            )

        return {
            "answer": answer,
            "action_url": "/reports",
            "action_label": "View EOL Report"
        }


    # ========================================
    # FIND SERIAL NUMBER
    # ========================================

    serial_search_phrases = (
        "serial",
        "serial number",
        "find asset",
        "find device",
        "look up",
        "lookup"
    )

    if any(
        phrase in normalized_question
        for phrase in serial_search_phrases
    ):

        searchable_assets = assets

        search_terms = [
            term.strip(
                ".,:;!?()[]{}"
            )
            for term in question.split()
        ]

        ignored_terms = {
            "find",
            "show",
            "me",
            "asset",
            "device",
            "serial",
            "number",
            "lookup",
            "look",
            "up",
            "please",
            "where",
            "is",
            "the",
            "with"
        }

        candidate_terms = [
            term
            for term in search_terms
            if (
                term.lower()
                not in ignored_terms
                and len(term) >= 3
            )
        ]

        matches = []

        for asset in searchable_assets:

            searchable_values = (
                clean_text(
                    asset.get(
                        "serial_number"
                    )
                ),
                clean_text(
                    asset.get(
                        "computer_name"
                    )
                ),
                clean_text(
                    asset.get("model")
                )
            )

            searchable_text = " ".join(
                searchable_values
            ).lower()

            if any(
                term.lower()
                in searchable_text
                for term in candidate_terms
            ):

                matches.append(asset)

        if not matches:

            return {
                "answer": (
                    "I could not find an active "
                    "asset matching that serial "
                    "number, computer name, or model."
                )
            }

        first_match = matches[0]

        response = {
            "answer":
                assistant_asset_summary(
                    first_match
                )
        }

        response["action_url"] = (
            asset_detail_url(
                first_match
            )
        )

        response["action_label"] = (
            "Open Asset"
        )

        if len(matches) > 1:

            response["answer"] += (
                f" I found {len(matches)} "
                "possible matches and displayed "
                "the first result."
            )

        return response


    # ========================================
    # GENERAL FILTERING
    # ========================================

    filtered_assets = [
        asset
        for asset in assets
        if assistant_asset_matches(
            asset=asset,
            asset_type=asset_type,
            facility=facility,
            status=status
        )
    ]


    # ========================================
    # COUNT QUESTION
    # ========================================

    count_question = any(
        phrase in normalized_question
        for phrase in (
            "how many",
            "count",
            "total",
            "number of"
        )
    )

    if count_question:

        description_parts = []

        if status:

            description_parts.append(
                status.title()
            )

        if asset_type:

            description_parts.append(
                (
                    "laptops"
                    if asset_type == "LAPTOP"
                    else "desktops"
                )
            )

        else:

            description_parts.append(
                "assets"
            )

        if facility:

            description_parts.append(
                f"in {facility}"
            )

        description = " ".join(
            description_parts
        )

        action_url = (
            "/laptops"
            if asset_type == "LAPTOP"
            else "/desktops"
            if asset_type == "DESKTOP"
            else "/reports"
        )

        return {
            "answer": (
                f"There are "
                f"{len(filtered_assets)} "
                f"{description} in the active "
                "AssetTrack inventory."
            ),
            "action_url": action_url,
            "action_label": (
                "View Results"
            )
        }


    # ========================================
    # SHOW/LIST QUESTION
    # ========================================

    list_question = any(
        phrase in normalized_question
        for phrase in (
            "show",
            "list",
            "display",
            "which",
            "what assets",
            "what laptops",
            "what desktops"
        )
    )

    if (
        list_question
        or asset_type
        or facility
        or status
    ):

        if not filtered_assets:

            return {
                "answer": (
                    "I could not find any active "
                    "assets matching those filters."
                )
            }

        sample_assets = (
            filtered_assets[:5]
        )

        sample_text = " ".join(
            assistant_asset_summary(asset)
            + "."
            for asset in sample_assets
        )

        remaining = (
            len(filtered_assets)
            - len(sample_assets)
        )

        answer = (
            f"I found "
            f"{len(filtered_assets)} matching "
            f"asset"
            f"{'' if len(filtered_assets) == 1 else 's'}. "
            f"{sample_text}"
        )

        if remaining > 0:

            answer += (
                f" There are {remaining} "
                "additional matching assets."
            )

        action_url = (
            "/laptops"
            if asset_type == "LAPTOP"
            else "/desktops"
            if asset_type == "DESKTOP"
            else "/reports"
        )

        return {
            "answer": answer,
            "action_url": action_url,
            "action_label": "View Inventory"
        }


    # ========================================
    # HELP FALLBACK
    # ========================================

    return {
        "answer": (
            "I can help with inventory counts, "
            "facilities, statuses, serial numbers, "
            "computer names, upcoming EOL dates, "
            "and registered users. Try asking "
            "\"How many laptops are in CO?\" or "
            "\"Find serial SN1234567\"."
        )
    }


@app.post("/api/assistant")
async def assettrack_assistant_api(
    request: Request
):

    try:

        body = await request.json()

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid request body."
        )

    question = clean_text(
        body.get("question")
    )

    if not question:

        raise HTTPException(
            status_code=400,
            detail="A question is required."
        )

    return get_assistant_response(
        question
    )


# ========================================
# HEALTH CHECK
# ========================================

@app.get("/health")
def health():

    return {
        "status": "ok"
    }
