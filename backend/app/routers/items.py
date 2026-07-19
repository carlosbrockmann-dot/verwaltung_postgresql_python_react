from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectRead
from app.services.event_service import EventService

router = APIRouter(prefix="/items", tags=["items"])


def get_repo(db: Session = Depends(get_db)) -> ProjectRepository:
    return ProjectRepository(db)


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ProjectCreate,
    repo: ProjectRepository = Depends(get_repo),
) -> ProjectRead:
    project = repo.create(payload)
    EventService().log_event(
        event="item_created",
        user=payload.owner,
        details={"item_id": project.id, "name": project.name},
    )
    return project


@router.get("", response_model=list[ProjectRead])
def list_items(repo: ProjectRepository = Depends(get_repo)) -> list[ProjectRead]:
    return repo.list_all()


@router.get("/{item_id}", response_model=ProjectRead)
def get_item(
    item_id: int,
    repo: ProjectRepository = Depends(get_repo),
) -> ProjectRead:
    project = repo.get_by_id(item_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Item nicht gefunden")
    return project


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    repo: ProjectRepository = Depends(get_repo),
) -> None:
    project = repo.get_by_id(item_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Item nicht gefunden")
    owner = project.owner
    repo.delete(project)
    EventService().log_event(
        event="item_deleted",
        user=owner,
        details={"item_id": item_id},
    )
