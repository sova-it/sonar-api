import logging

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from config import API_URL

from routes.auth_routes import router as auth_router, get_current_user
from routes.checkin_routes import router as checkin_router
from routes.public_routes import router as public_router
from routes.event_routes import router as event_router
from routes.notification_routes import router as notification_router
from routes.score_routes import router as score_router
from routes.subevent_routes import router as subevent_router
from routes.support_message_routes import router as support_router
from routes.user_routes import router as user_router
from routes.volunteer_task_assignment_routes import (
    router as volunteer_task_assignment_router,
)
from routes.volunteer_task_routes import router as volunteer_task_router

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

origins = [
    "https://sonar.specialolympicsva.org/",
    "http://localhost",
    "http://localhost:8081",
    API_URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

protected = [Depends(get_current_user)]

app.include_router(user_router, dependencies=protected)
app.include_router(event_router, dependencies=protected)
app.include_router(subevent_router, dependencies=protected)
app.include_router(score_router)
app.include_router(volunteer_task_router, dependencies=protected)
app.include_router(volunteer_task_assignment_router, dependencies=protected)
app.include_router(checkin_router, dependencies=protected)
app.include_router(support_router, dependencies=protected)
app.include_router(notification_router, dependencies=protected)
app.include_router(auth_router)
app.include_router(public_router)


@app.get("/docs", dependencies=protected, include_in_schema=False)
async def custom_docs():
    return get_swagger_ui_html(openapi_url="/openapi.json", title="SOVA API Docs")


@app.get("/openapi.json", dependencies=protected, include_in_schema=False)
async def custom_openapi():
    return get_openapi(title="SOVA API", version="1.0.0", routes=app.routes)


@app.get("/", dependencies=protected)
async def root():
    return {
        "status": "running", "message": "Welcome to the SOVA API. Try /users, /docs or one of the collections"
    }
