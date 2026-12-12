from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from schemas import TokenOut

from sqlalchemy.orm import Session
import models
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)  # users при старте, если нет

from auth import get_current_user
#from routers import *
from routers.routers_auth import echo, get_user, health, login, cabinet_page, EchoIn

from map import map_points

app = FastAPI(dependencies=[Depends(get_current_user)])
app.get("/", include_in_schema=False)(lambda: FileResponse("static/login.html"))

app.mount("/static", StaticFiles(directory="static"), name="static")
app.post("/login", response_model=TokenOut)(login)

app.get("/cabinet", include_in_schema=False)(cabinet_page)
app.post("/echo")(echo)
app.get("/health")(health)
app.get("/map", include_in_schema=False)(lambda: FileResponse("static/map.html"))
app.get("/api/map/points")(map_points)
app.get("/users/{username}")(get_user)


from routers.routers_search import search_page, api_search

app.get("/search", include_in_schema=False)(search_page)
app.get("/api/search")(api_search)

from routers.routers_auth import auth_exception_handler

app.exception_handler(401)(auth_exception_handler)
