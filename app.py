from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from database import (
    init_db,
    get_assets_by_type,
    get_asset_counts,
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