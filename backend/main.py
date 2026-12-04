from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .auth import install
from .database import config, load_home
from .iris.api import app as iris_api

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
app = FastAPI()
app.mount("/api/iris", iris_api, name="iris_api")
app.mount("/static", StaticFiles(directory=FRONTEND / "static"), name="static")
templates = Jinja2Templates(directory=str(FRONTEND / "templates"))

install(app, templates)

@app.get("/", response_class=HTMLResponse)
def project_list(request: Request):
    content = load_home()
    featured = next((p for p in content["projects"] if p["code"] == "DA1"), {})
    if featured and not featured["url"]:
        featured["url"] = config("DA1_FRONTEND_URL", default="") or str(request.url_for("iris_page"))
    return templates.TemplateResponse(
        request=request, name="projects.html", context={**content, "featured": featured},
    )


@app.get("/apps/iris", response_class=HTMLResponse)
def iris_page(request: Request):
    return templates.TemplateResponse(request=request, name="iris.html")
