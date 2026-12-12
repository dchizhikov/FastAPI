from fastapi import Depends, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from schemas import TokenOut
from auth import create_access_token, verify_password

from sqlalchemy.orm import Session
import models
from database import get_db
from models import User

class EchoIn(BaseModel):
    data: str

async def echo(payload: EchoIn):
    return JSONResponse({"echo": payload.data})

def get_user(username: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user.id, "username": user.username, "is_active": user.is_active}

def root():
    return {"message": "Hello World!"}

def health():
    return {"status": "healthy"}

def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    if not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return TokenOut(access_token=create_access_token(user.username))

def cabinet_page(request: Request):
    if not request.cookies.get("access_token"):
        return RedirectResponse("/", status_code=302)
    return FileResponse("static/cabinet.html")

async def auth_exception_handler(request: Request, exc: HTTPException):
    # Браузер (ждёт HTML) — редирект на форму логина; API-клиенты — честный JSON
    if "text/html" in request.headers.get("accept", ""):
        return RedirectResponse(url=f"/?next={request.url.path}", status_code=303)
    return JSONResponse(status_code=401, content={"detail": "Not authenticated"})
