from fastapi import APIRouter

from app.api.v1.endpoints import auth, clients, devices, lab, projects, tickets

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(clients.router, prefix="/clients", tags=["clients"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(devices.router, prefix="/devices", tags=["devices"])
api_router.include_router(lab.router, prefix="/lab", tags=["lab"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
