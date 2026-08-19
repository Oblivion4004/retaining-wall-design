from fastapi import APIRouter

from backend.app.models.project import Project
from backend.app.services.design_service import calculate_design


router = APIRouter()


@router.get("/design")
def design_status():
    return {
        "status": "ready",
        "message": "Design calculation endpoint is available.",
    }


@router.post("/design/calculate")
def calculate_project_design(
    project: Project,
):
    return calculate_design(project)
