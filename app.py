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
    update_asset
)


app = FastAPI(title="DHL AssetTrack")

templates = Jinja2Templates(directory="templates")

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# Initialize database
init_db()


@app.get("/")
def dashboard(request: Request):

    counts = get_asset_counts()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "counts": counts
        }
    )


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


@app.get("/users")
def users(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={}
    )


@app.get("/import")
def import_inventory(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={}
    )


@app.get("/reports")
def reports(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={}
    )

@app.get("/laptops/add", response_class=HTMLResponse)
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

    create_asset({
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

    return RedirectResponse(
        url="/laptops",
        status_code=303
    )

@app.get("/laptops/{asset_id}/edit", response_class=HTMLResponse)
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

    asset = get_asset_by_id(asset_id)

    if not asset:
        return HTMLResponse(
            content="Asset not found",
            status_code=404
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
            "docking_station_charger": docking_station_charger,
            "type_c_rj45": type_c_rj45,
            "comments": comments,
            "previous_assignee": previous_assignee,
            "remarks": remarks,
            "ad": ad
        }
    )

    return RedirectResponse(
        url="/laptops",
        status_code=303
    )