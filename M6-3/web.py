"""화면을 만드는 공통 도구."""
from pathlib import Path

from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def page(request: Request, name: str, status_code: int = 200, **context):
    context["user"] = getattr(request.state, "user", None)
    session = request.scope.get("session")   # 예상 못 한 오류(500) 때는 세션이 없을 수 있다
    context["flash"] = session.pop("flash", None) if session is not None else None  # 한 번만 보여 주는 알림
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def redirect(request: Request, url: str, message: str | None = None) -> RedirectResponse:
    if message:
        request.session["flash"] = message
    return RedirectResponse(url, status_code=303)
