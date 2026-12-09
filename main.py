from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)  # users при старте, если нет


from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from html_templates import login_page
from routers import *

app = FastAPI()

#app.get("/")(root)
app.get("/", response_class=HTMLResponse)(lambda: login_page)
app.get("/health")(health)
app.post("/echo")(echo)
app.get("/users/{username}")(get_user)
