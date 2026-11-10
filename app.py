from pathlib import Path
from uuid import uuid4

from fastapi import (
    FastAPI,
    Request,
    Form,
    File,
    UploadFile,
    HTTPException
)

from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from fastapi.responses import (
    HTMLResponse,
    RedirectResponse,
    FileResponse
)

from database import (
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
    log_activity,
    get_audit_log,
    get_asset_history,

    # Accessories
    get_accessories_by_asset,
    add_accessory,
    delete_accessory,

    # Attachments
    get_attachments_by_asset,
    get_attachment_by_id,
    create_attachment,
    delete_attachment_record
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
# FILE UPLOAD CONFIGURATION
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
# INITIALIZE DATABASE
# ========================================

init_db()


# ========================================
# DASHBOARD
# ========================================

@app.get("/dashboard")
def dashboard(request: Request):

    counts = get_asset_counts()
    facilities = get_assets_by_facility()
    statuses = get_assets_by_status()
    upcoming_eol = get_upcoming_eol()
    recent_activity = get_recent_activity(5)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "counts": counts,
            "facilities": facilities,
            "statuses": statuses,
            "upcoming_eol": upcoming_eol,
            "recent_activity": recent_activity
        }
    )
    

# ========================================
# LOGIN
# ========================================

@app.get("/")
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@app.post("/login")
def login():

    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )

# ========================================
# LAPTOP INVENTORY
# ========================================

@app.get("/laptops")
def laptops(
    request: Request
):

    assets = get_assets_by_type(
        "LAPTOP"
    )


    return templates.TemplateResponse(
        request=request,
        name="laptops.html",
        context={
            "assets": assets
        }
    )


# ========================================
# DESKTOP INVENTORY
# ========================================

@app.get("/desktops")
def desktops(
    request: Request
):

    assets = get_assets_by_type(
        "DESKTOP"
    )


    return templates.TemplateResponse(
        request=request,
        name="desktops.html",
        context={
            "assets": assets
        }
    )


# ========================================
# USERS
# ========================================

@app.get("/users")
def users(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={}
    )


# ========================================
# IMPORT
# ========================================

@app.get("/import")
def import_inventory(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={}
    )


# ========================================
# REPORTS
# ========================================

@app.get("/reports")
def reports(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={}
    )


# ========================================
# AUDIT LOG
# ========================================

@app.get("/audit-log")
def audit_log_page(
    request: Request
):

    activities = get_audit_log()


    return templates.TemplateResponse(
        request=request,
        name="audit_log.html",
        context={
            "activities": activities
        }
    )


# ========================================
# ARCHIVED ASSETS
# ========================================

@app.get("/archived-assets")
def archived_assets(
    request: Request
):

    assets = get_archived_assets()


    return templates.TemplateResponse(
        request=request,
        name="archive.html",
        context={
            "assets": assets
        }
    )


# ========================================
# RESTORE ARCHIVED ASSET
# ========================================

@app.post("/assets/{asset_id}/restore")
def restore_archived_asset(
    asset_id: int
):

    asset = get_asset_by_id(
        asset_id
    )


    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )


    restore_asset(
        asset_id
    )


    log_activity(
        asset_id=asset_id,
        action="ASSET_RESTORED",
        description=(
            f"{asset['asset_type'].title()} "
            "restored to active inventory"
        )
    )


    return RedirectResponse(
        url="/archived-assets",
        status_code=303
    )


# ========================================
# ADD LAPTOP PAGE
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


# ========================================
# CREATE LAPTOP
# ========================================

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

    clean_serial_number = (
        serial_number.strip()
    )


    if not clean_serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )


    asset_id = create_asset({
        "asset_type": "LAPTOP",
        "status": status.strip(),
        "name": name.strip(),
        "email_address": email_address.strip(),
        "facility": facility.strip(),
        "function": function.strip(),
        "model": model.strip(),
        "serial_number": clean_serial_number,
        "computer_name": computer_name.strip(),
        "part_of": part_of.strip(),
        "po_number": po_number.strip(),
        "acquisition_date": acquisition_date.strip(),
        "eol_date": eol_date.strip(),
        "laptop_charger": laptop_charger.strip(),
        "monitor": monitor.strip(),
        "keyboard": keyboard.strip(),
        "mouse": mouse.strip(),
        "docking_station": docking_station.strip(),
        "docking_station_charger":
            docking_station_charger.strip(),
        "type_c_rj45": type_c_rj45.strip(),
        "comments": comments.strip(),
        "previous_assignee":
            previous_assignee.strip(),
        "remarks": remarks.strip(),
        "ad": ad.strip()
    })


    log_activity(
        asset_id=asset_id,
        action="ASSET_CREATED",
        description="Laptop added to inventory",
        new_value=clean_serial_number
    )


    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


# ========================================
# UPDATE LAPTOP
# ========================================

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

    asset = get_asset_by_id(
        asset_id
    )


    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


    # Preserve old values for audit logging

    old_status = (
        asset["status"]
        or ""
    )

    old_name = (
        asset["name"]
        or ""
    )

    old_facility = (
        asset["facility"]
        or ""
    )

    old_computer_name = (
        asset["computer_name"]
        or ""
    )

    old_eol_date = (
        asset["eol_date"]
        or ""
    )


    # Normalize incoming form values

    status = status.strip()

    name = name.strip()

    email_address = email_address.strip()

    facility = facility.strip()

    function = function.strip()

    model = model.strip()

    serial_number = serial_number.strip()

    computer_name = computer_name.strip()

    part_of = part_of.strip()

    po_number = po_number.strip()

    acquisition_date = acquisition_date.strip()

    eol_date = eol_date.strip()

    laptop_charger = laptop_charger.strip()

    monitor = monitor.strip()

    keyboard = keyboard.strip()

    mouse = mouse.strip()

    docking_station = docking_station.strip()

    docking_station_charger = (
        docking_station_charger.strip()
    )

    type_c_rj45 = type_c_rj45.strip()

    comments = comments.strip()

    previous_assignee = (
        previous_assignee.strip()
    )

    remarks = remarks.strip()

    ad = ad.strip()


    if not serial_number:

        raise HTTPException(
            status_code=400,
            detail="Serial number is required"
        )


    update_asset(
        asset_id,
        {
            "status": status,
            "name": name,
            "email_address": email_address,
            "facility": facility,
            "function": function,
            "model": model,
            "serial_number": serial_number,
            "computer_name": computer_name,
            "part_of": part_of,
            "po_number": po_number,
            "acquisition_date": acquisition_date,
            "eol_date": eol_date,
            "laptop_charger": laptop_charger,
            "monitor": monitor,
            "keyboard": keyboard,
            "mouse": mouse,
            "docking_station": docking_station,
            "docking_station_charger":
                docking_station_charger,
            "type_c_rj45": type_c_rj45,
            "comments": comments,
            "previous_assignee":
                previous_assignee,
            "remarks": remarks,
            "ad": ad
        }
    )


    # ----------------------------------------
    # AUDIT IMPORTANT CHANGES
    # ----------------------------------------

    if old_name != name:

        log_activity(
            asset_id=asset_id,
            action="ASSIGNEE_CHANGED",
            description="Laptop assignee changed",
            old_value=old_name,
            new_value=name
        )


    if old_status != status:

        log_activity(
            asset_id=asset_id,
            action="STATUS_CHANGED",
            description="Laptop status changed",
            old_value=old_status,
            new_value=status
        )


    if old_facility != facility:

        log_activity(
            asset_id=asset_id,
            action="FACILITY_CHANGED",
            description="Laptop facility changed",
            old_value=old_facility,
            new_value=facility
        )


    if old_computer_name != computer_name:

        log_activity(
            asset_id=asset_id,
            action="COMPUTER_NAME_CHANGED",
            description="Computer name changed",
            old_value=old_computer_name,
            new_value=computer_name
        )


    if old_eol_date != eol_date:

        log_activity(
            asset_id=asset_id,
            action="EOL_CHANGED",
            description="Laptop EOL date changed",
            old_value=old_eol_date,
            new_value=eol_date
        )


    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


# ========================================
# ARCHIVE LAPTOP
# ========================================

@app.post("/laptops/{asset_id}/archive")
def archive_laptop(
    asset_id: int
):

    asset = get_asset_by_id(
        asset_id
    )


    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


    archive_asset(
        asset_id
    )


    log_activity(
        asset_id=asset_id,
        action="ASSET_ARCHIVED",
        description=(
            "Laptop archived from active inventory"
        )
    )


    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


# ========================================
# ADD ACCESSORY
# ========================================

@app.post(
    "/laptops/{asset_id}/accessories/add"
)
def add_laptop_accessory(
    asset_id: int,
    accessory_type: str = Form(...),
    serial_number: str = Form(""),
    remarks: str = Form("")
):

    asset = get_asset_by_id(
        asset_id
    )


    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


    accessory_type = accessory_type.strip()

    serial_number = serial_number.strip()

    remarks = remarks.strip()


    if not accessory_type:

        raise HTTPException(
            status_code=400,
            detail="Accessory type is required"
        )


    add_accessory(
        asset_id=asset_id,
        accessory_type=accessory_type,
        serial_number=serial_number,
        remarks=remarks
    )


    log_activity(
        asset_id=asset_id,
        action="ACCESSORY_ADDED",
        description=(
            f"{accessory_type} added to laptop"
        ),
        new_value=(
            serial_number
            or accessory_type
        )
    )


    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=accessories"
        ),
        status_code=303
    )


# ========================================
# DELETE ACCESSORY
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
            detail="Laptop not found"
        )


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


    delete_accessory(
        accessory_id
    )


    log_activity(
        asset_id=asset_id,
        action="ACCESSORY_REMOVED",
        description=(
            "Accessory removed from laptop"
        )
    )


    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=accessories"
        ),
        status_code=303
    )


# ========================================
# LAPTOP DETAILS
# Keep this route after the fixed laptop
# routes such as /laptops/add.
# ========================================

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


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


    accessories = get_accessories_by_asset(
        asset_id
    )


    history = get_asset_history(
        asset_id
    )


    attachments = get_attachments_by_asset(
        asset_id
    )


    return templates.TemplateResponse(
        request=request,
        name="laptop_detail.html",
        context={
            "asset": asset,
            "accessories": accessories,
            "history": history,
            "attachments": attachments
        }
    )


# ========================================
# DOCUMENT UPLOAD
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

    asset = get_asset_by_id(
        asset_id
    )


    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )


    if asset["asset_type"] != "LAPTOP":

        raise HTTPException(
            status_code=400,
            detail="Asset is not a laptop"
        )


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
                document_type.strip()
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
            notes=notes.strip()
        )


        log_activity(
            asset_id=asset_id,
            action="DOCUMENT_ADDED",
            description=(
                "Document attached to laptop"
            ),
            new_value=original_filename
        )

    except Exception:

        if saved_file.exists():
            saved_file.unlink()

        raise


    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=documents"
        ),
        status_code=303
    )


# ========================================
# VIEW DOCUMENT
# ========================================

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


# ========================================
# DOWNLOAD DOCUMENT
# ========================================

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


# ========================================
# DELETE DOCUMENT
# ========================================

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


    removed_attachment = (
        delete_attachment_record(
            attachment_id
        )
    )


    if removed_attachment is None:

        raise HTTPException(
            status_code=404,
            detail="Document record not found"
        )


    file_path = Path(
        removed_attachment["file_path"]
    )


    if file_path.exists():
        file_path.unlink()


    log_activity(
        asset_id=asset_id,
        action="DOCUMENT_REMOVED",
        description=(
            "Document removed from laptop"
        ),
        old_value=attachment[
            "original_filename"
        ]
    )


    return RedirectResponse(
        url=(
            f"/laptops/{asset_id}"
            "?tab=documents"
        ),
        status_code=303
    )