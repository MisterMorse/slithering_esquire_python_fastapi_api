import os
from contextlib import asynccontextmanager
from urllib.parse import quote_plus

from beanie import init_beanie
from dotenv import load_dotenv
from fastapi import FastAPI
from pymongo import AsyncMongoClient

from app.api.v1.api import router_v1_root
from app.models.case import CaseDocument


load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    db_host = os.getenv("DB_HOST")
    db_username = quote_plus(os.getenv("DB_USERNAME"))
    db_password = quote_plus(os.getenv("DB_PASSWORD"))
    app.state.client = AsyncMongoClient(db_host % (db_username, db_password))
    await init_beanie(database=app.state.client.get_database("slithering_esquire"), document_models=[ CaseDocument ])
    yield
    app.state.client.close()

app = FastAPI(lifespan=lifespan)

app.include_router(router_v1_root)

@app.get("/")
async def root():
    return {
        "status": "Healthy"
    }
