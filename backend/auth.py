"""Session cookie for the server-rendered portal. Supabase validates the token."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request as HttpRequest, urlopen

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from starlette.concurrency import run_in_threadpool

from .database import key, url

COOKIE = "ml_session"


def verified(token):
    if not url or not key:
        raise HTTPException(503, "Chưa cấu hình Supabase.")
    if not token or len(token) > 8000 or not token.isascii() or not token.isprintable():
        return False
    req = HttpRequest(f"{url}/auth/v1/user", headers={"apikey": key, "Authorization": f"Bearer {token}"})
    try:
        with urlopen(req, timeout=6) as result:
            return bool(json.load(result).get("id"))
    except HTTPError as exc:
        if exc.code in (400, 401, 403):
            return False
        raise HTTPException(503, "Dịch vụ xác thực tạm thời không khả dụng.") from exc
    except (URLError, OSError, ValueError) as exc:
        raise HTTPException(503, "Không kết nối được dịch vụ xác thực.") from exc


def install(app, templates):
    @app.middleware("http")
    async def check_login(request: Request, call_next):
        path = request.url.path
        if path.startswith("/static/") or path in ("/login", "/auth/session"):
            return await call_next(request)
        try:
            valid = await run_in_threadpool(verified, request.cookies.get(COOKIE))
        except HTTPException as exc:
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
        if not valid:
            if path.startswith("/api/"):
                return JSONResponse({"detail": "Cần đăng nhập."}, status_code=401)
            return RedirectResponse("/login?next=iris" if path == "/apps/iris" else "/login")
        response = await call_next(request)
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.get("/login")
    def login(request: Request):
        return templates.TemplateResponse(request=request, name="login.html",
            context={"auth_url": url, "public_key": key},
            headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    @app.post("/auth/session")
    def session(request: Request):
        if request.headers.get("x-portal-session") != "1":
            raise HTTPException(403)
        response = Response(status_code=204)
        authorization = request.headers.get("authorization", "")
        if not authorization:
            response.delete_cookie(COOKIE, path="/")
            return response
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not verified(token):
            raise HTTPException(401)
        response.set_cookie(COOKIE, token, httponly=True, samesite="lax",
                            secure=request.url.scheme == "https", path="/")
        return response
