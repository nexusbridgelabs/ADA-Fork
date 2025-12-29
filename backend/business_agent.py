from typing import Any, Dict, List, Optional

from project_manager import ProjectManager


class BusinessAgent:
    """Lightweight orchestration layer for business project tracking."""

    def __init__(self, project_manager: ProjectManager):
        self.pm = project_manager

    def create_project(self, name: str, meta: Optional[Dict[str, Any]] = None):
        created, msg = self.pm.create_project(name, meta=meta)
        if created:
            self.pm.switch_project(name)
        return {"created": created, "message": msg, "current": self.pm.current_project}

    def switch_project(self, name: str):
        ok, msg = self.pm.switch_project(name)
        return {"switched": ok, "message": msg, "current": self.pm.current_project}

    def list_projects(self):
        return {"projects": self.pm.list_projects(), "current": self.pm.current_project}

    def add_task(
        self,
        title: str,
        status: str = "todo",
        owner: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        notes: Optional[str] = None,
        project: Optional[str] = None,
    ):
        task = self.pm.add_task(title, status=status, owner=owner, due_date=due_date, tags=tags, notes=notes, name=project)
        return {"task": task, "project": project or self.pm.current_project}

    def update_task(self, task_id: str, updates: Dict[str, Any], project: Optional[str] = None):
        task = self.pm.update_task(task_id, updates, name=project)
        return {"task": task, "project": project or self.pm.current_project}

    def add_resource(
        self,
        title: str,
        link: str,
        resource_type: str = "link",
        note: Optional[str] = None,
        project: Optional[str] = None,
    ):
        resource = self.pm.add_resource(title, link, resource_type=resource_type, note=note, name=project)
        return {"resource": resource, "project": project or self.pm.current_project}

    def update_meta(self, updates: Dict[str, Any], project: Optional[str] = None):
        meta = self.pm.update_meta(updates, name=project)
        return {"meta": meta, "project": project or self.pm.current_project}

    def add_journal_entry(self, entry: str, tags: Optional[List[str]] = None, project: Optional[str] = None):
        record = self.pm.add_journal_entry(entry, tags=tags, name=project)
        return {"entry": record, "project": project or self.pm.current_project}

    def dashboard(self, project: Optional[str] = None):
        target = project or self.pm.current_project
        return self.pm.dashboard(name=target)
