from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from schemas import TokenOut

from sqlalchemy.orm import Session
import models
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)  # users при старте, если нет

#from html_templates import login_page
from auth import get_current_user
from routers import *
from map import map_points

app = FastAPI(dependencies=[Depends(get_current_user)])

#app.get("/")(root)
#app.get("/", response_class=HTMLResponse)(lambda: login_page)
app.get("/health")(health)
app.post("/echo")(echo)
app.get("/users/{username}")(get_user)

@app.get("/", include_in_schema=False)
def login_page():
    return FileResponse("static/login.html")

app.mount("/static", StaticFiles(directory="static"), name="static")
app.post("/login", response_model=TokenOut)(login)

app.get("/map", include_in_schema=False)(lambda: FileResponse("static/map.html"))
app.get("/api/map/points")(map_points)

app.get("/cabinet", include_in_schema=False)(cabinet_page)
