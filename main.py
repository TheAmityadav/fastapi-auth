from fastapi import FastAPI
from auth.routes import auth
from auth.db import create_db_on_start
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_on_start()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(auth)



@app.get("/")
def hello():
    return {"msg" : "Hello from root of fastapi"}