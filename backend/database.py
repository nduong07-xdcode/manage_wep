import json
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException
from starlette.config import Config

BACKEND = Path(__file__).resolve().parent
env_file = BACKEND / ".env"
config = Config(env_file if env_file.exists() else None, encoding="utf-8-sig")
url = config("SUPABASE_URL", default="").rstrip("/")
key = config("SUPABASE_PUBLISHABLE_KEY", default="")


def read_rows(query):
    request = Request(f"{url}/rest/v1/{query}", headers={"apikey": key})
    with urlopen(request, timeout=5) as response:
        return json.load(response)


def load_home():
    if not url and not key:
        return json.loads((BACKEND / "preview.json").read_text(encoding="utf-8"))
    if not url or not key:
        raise HTTPException(503, "Thiếu cấu hình Supabase trong backend/.env.")
    try:
        projects = read_rows("portfolio_projects?select=code,name,description,status,url&order=code.asc")
        profiles = read_rows("portfolio_profile?select=name,bio,email,github&id=eq.1")
    except (URLError, OSError, ValueError) as exc:
        raise HTTPException(503, "Không đọc được dữ liệu từ Supabase.") from exc
    if not profiles:
        raise HTTPException(503, "Thiếu hồ sơ About Me trong Supabase.")
    return {"projects": projects, "profile": profiles[0]}
