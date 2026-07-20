from fastapi import FastAPI, Request, Response
from mangum import Mangum
import asyncio
from fastapi.middleware.cors import CORSMiddleware

from app.router.routes import route
from app.utils.logger import logger, log_smart_event
from app.core.database import AsyncSessionLocal

app = FastAPI(
    title="Analytics Service API",
    description="Customer behavior analytics ingestion API for Sapana Fertilizer",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure an event loop exists (required for Lambda cold starts)
try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)


@app.middleware("http")
async def db_session_middleware(request: Request, call_next):
    """
    Creates a DB session per request and guarantees it is closed after,
    even on errors. Prevents zombie connections in Lambda environments.
    """
    response = Response("Internal Server Error", status_code=500)
    try:
        request.state.db = AsyncSessionLocal()
        response = await call_next(request)
    finally:
        await request.state.db.close()
    return response


app.include_router(route)

mangum_handler = Mangum(app, lifespan="off")


@logger.inject_lambda_context(
    log_event=False,
    correlation_id_path='headers."x-correlation-id"',
)
def handler(event, context):
    log_smart_event(event)
    return mangum_handler(event, context)
