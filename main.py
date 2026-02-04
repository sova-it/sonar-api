from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import API_URL

from routes.auth_routes import router as auth_router
from routes.checkin_routes import router as checkin_router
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

app = FastAPI()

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

app.include_router(user_router)
app.include_router(event_router)
app.include_router(subevent_router)
app.include_router(score_router)
app.include_router(volunteer_task_router)
app.include_router(volunteer_task_assignment_router)
app.include_router(checkin_router)
app.include_router(support_router)
app.include_router(notification_router)
app.include_router(auth_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to the SOVA API. Try /users, /docs or one of the collections"
    }
