from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse

from database import (
    init_db,
    get_asset_counts,
    get_assets_by_type,
    create_asset,
    get_asset_by_id,
    update_asset,
    archive_asset,
    get_assets_by_facility,
    get_assets_by_status,
    get_upcoming_eol,
    log_activity,
    get_recent_activity
)


app = FastAPI(title="DHL AssetTrack")

templates = Jinja2Templates(directory="templates")

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# ========================================
# INITIALIZE DATABASE
# ========================================

init_db()


# ========================================
# DASHBOARD
# ========================================

@app.get("/")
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
# LAPTOPS
# ========================================

@app.get("/laptops")
def laptops(request: Request):

    assets = get_assets_by_type("LAPTOP")

    return templates.TemplateResponse(
        request=request,
        name="laptops.html",
        context={
            "assets": assets
        }
    )


# ========================================
# DESKTOPS
# ========================================

@app.get("/desktops")
def desktops(request: Request):

    assets = get_assets_by_type("DESKTOP")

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
def users(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={}
    )


# ========================================
# IMPORT
# ========================================

@app.get("/import")
def import_inventory(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={}
    )


# ========================================
# REPORTS
# ========================================

@app.get("/reports")
def reports(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={}
    )


# ========================================
# ADD LAPTOP
# ========================================

@app.get(
    "/laptops/add",
    response_class=HTMLResponse
)
async def add_laptop_page(request: Request):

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
    po_number: str = Form(""),
    acquisition_date: str = Form(""),
    eol_date: str = Form(""),
    laptop_charger: str = Form(""),
    monitor: str = Form(""),
    keyboard: str = Form(""),
    mouse: str = Form(""),
    docking_station: str = Form(""),
    docking_station_charger: str = Form(""),
    type_c_rj45: str = Form("")
):

    # ----------------------------------------
    # CREATE LAPTOP
    # ----------------------------------------

    asset_id = create_asset({
        "asset_type": "LAPTOP",
        "status": status,
        "name": name,
        "email_address": email_address,
        "facility": facility,
        "function": function,
        "model": model,
        "serial_number": serial_number,
        "computer_name": computer_name,
        "po_number": po_number,
        "acquisition_date": acquisition_date,
        "eol_date": eol_date,
        "laptop_charger": laptop_charger,
        "monitor": monitor,
        "keyboard": keyboard,
        "mouse": mouse,
        "docking_station": docking_station,
        "docking_station_charger": docking_station_charger,
        "type_c_rj45": type_c_rj45
    })


    # ----------------------------------------
    # AUDIT LOG
    # ----------------------------------------

    log_activity(
        asset_id=asset_id,
        action="ASSET_CREATED",
        description="Laptop added to inventory"
    )


    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


# ========================================
# EDIT LAPTOP PAGE
# ========================================

@app.get(
    "/laptops/{asset_id}/edit",
    response_class=HTMLResponse
)
async def edit_laptop_page(
    request: Request,
    asset_id: int
):

    asset = get_asset_by_id(asset_id)

    if not asset:

        return HTMLResponse(
            content="Asset not found",
            status_code=404
        )


    if asset["asset_type"] != "LAPTOP":

        return HTMLResponse(
            content="This asset is not a laptop.",
            status_code=400
        )


    return templates.TemplateResponse(
        request=request,
        name="edit_laptop.html",
        context={
            "asset": asset
        }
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

    # ----------------------------------------
    # GET OLD RECORD
    # ----------------------------------------

    asset = get_asset_by_id(asset_id)

    if not asset:

        return HTMLResponse(
            content="Asset not found",
            status_code=404
        )


    if asset["asset_type"] != "LAPTOP":

        return HTMLResponse(
            content="This asset is not a laptop.",
            status_code=400
        )


    # ----------------------------------------
    # STORE OLD VALUES
    # ----------------------------------------

    old_status = asset["status"]
    old_name = asset["name"]
    old_facility = asset["facility"]
    old_computer_name = asset["computer_name"]
    old_eol_date = asset["eol_date"]


    # ----------------------------------------
    # UPDATE LAPTOP
    # ----------------------------------------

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
            "docking_station_charger": docking_station_charger,
            "type_c_rj45": type_c_rj45,
            "comments": comments,
            "previous_assignee": previous_assignee,
            "remarks": remarks,
            "ad": ad
        }
    )


    # ========================================
    # AUDIT IMPORTANT CHANGES
    # ========================================


    # ----------------------------------------
    # ASSIGNEE CHANGE
    # ----------------------------------------

    if (old_name or "") != (name or ""):

        log_activity(
            asset_id=asset_id,
            action="ASSIGNEE_CHANGED",
            description="Laptop assignee changed",
            old_value=old_name,
            new_value=name
        )


    # ----------------------------------------
    # STATUS CHANGE
    # ----------------------------------------

    if (old_status or "") != (status or ""):

        log_activity(
            asset_id=asset_id,
            action="STATUS_CHANGED",
            description="Laptop status changed",
            old_value=old_status,
            new_value=status
        )


    # ----------------------------------------
    # FACILITY CHANGE
    # ----------------------------------------

    if (old_facility or "") != (facility or ""):

        log_activity(
            asset_id=asset_id,
            action="FACILITY_CHANGED",
            description="Laptop facility changed",
            old_value=old_facility,
            new_value=facility
        )


    # ----------------------------------------
    # COMPUTER NAME CHANGE
    # ----------------------------------------

    if (
        (old_computer_name or "")
        !=
        (computer_name or "")
    ):

        log_activity(
            asset_id=asset_id,
            action="COMPUTER_NAME_CHANGED",
            description="Computer name changed",
            old_value=old_computer_name,
            new_value=computer_name
        )


    # ----------------------------------------
    # EOL CHANGE
    # ----------------------------------------

    if (
        (old_eol_date or "")
        !=
        (eol_date or "")
    ):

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
def archive_laptop(asset_id: int):

    asset = get_asset_by_id(asset_id)

    if not asset:

        return HTMLResponse(
            content="Asset not found",
            status_code=404
        )


    if asset["asset_type"] != "LAPTOP":

        return HTMLResponse(
            content="This asset is not a laptop.",
            status_code=400
        )


    archive_asset(asset_id)


    # ----------------------------------------
    # AUDIT LOG
    # ----------------------------------------

    log_activity(
        asset_id=asset_id,
        action="ASSET_ARCHIVED",
        description="Laptop archived from active inventory"
    )


    return RedirectResponse(
        url="/laptops",
        status_code=303
    )


# ========================================
# LAPTOP DETAILS
# ========================================

@app.get("/laptops/{asset_id}")
def laptop_detail(
    request: Request,
    asset_id: int
):

    asset = get_asset_by_id(asset_id)

    if not asset:

        return templates.TemplateResponse(
            request=request,
            name="laptop_detail.html",
            context={
                "asset": None
            },
            status_code=404
        )


    return templates.TemplateResponse(
        request=request,
        name="laptop_detail.html",
        context={
            "asset": asset
        }
    )