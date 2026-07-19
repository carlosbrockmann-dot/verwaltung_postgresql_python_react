from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate


class ProjectRepository:
    """Datenzugriff für Projekte (Single Responsibility)."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, data: ProjectCreate) -> Project:
        project = Project(
            name=data.name,
            owner=data.owner,
            status=data.status.value,
        )
        self._db.add(project)
        self._db.commit()
        self._db.refresh(project)
        return project

    def list_all(self) -> list[Project]:
        return list(self._db.scalars(select(Project).order_by(Project.id)).all())

    def get_by_id(self, project_id: int) -> Project | None:
        return self._db.get(Project, project_id)

    def delete(self, project: Project) -> None:
        self._db.delete(project)
        self._db.commit()
