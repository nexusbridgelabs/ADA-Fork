import os
import json
import shutil
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

class ProjectManager:
    def __init__(self, workspace_root: str):
        self.workspace_root = Path(workspace_root)
        self.projects_dir = self.workspace_root / "projects"
        self.current_project = "temp"

        # Ensure projects root exists
        if not self.projects_dir.exists():
            self.projects_dir.mkdir(parents=True)

        # Clear temp project on startup if it exists
        temp_path = self.projects_dir / "temp"
        if temp_path.exists():
            print("[ProjectManager] Clearing temp project...")
            shutil.rmtree(temp_path)

        # Ensure temp project receives fresh creation
        self.create_project("temp")

    def create_project(self, name: str, meta: Optional[Dict[str, Any]] = None):
        """Creates a new project directory with subfolders and metadata."""
        # Sanitize name to be safe for filesystem
        safe_name = "".join([c for c in name if c.isalnum() or c in (" ", "-", "_")]).strip()
        project_path = self.projects_dir / safe_name

        if project_path.exists():
            return False, f"Project '{safe_name}' already exists."

        project_path.mkdir(parents=True)
        for folder in ["notes", "resources", "artifacts"]:
            (project_path / folder).mkdir(parents=True, exist_ok=True)

        # Seed metadata and empty collections
        meta_payload = {
            "name": safe_name,
            "status": "planning",
            "scope": "",
            "repo_url": "",
            "guidelines": [],
            "tags": [],
            "created_at": time.time(),
        }
        if meta:
            meta_payload.update({k: v for k, v in meta.items() if v is not None})

        self._save_json(project_path / "meta.json", meta_payload)
        self._save_json(project_path / "tasks.json", [])
        self._save_json(project_path / "resources.json", [])
        (project_path / "journal.jsonl").touch()

        print(f"[ProjectManager] Created project: {safe_name}")
        return True, f"Project '{safe_name}' created."

    def switch_project(self, name: str):
        """Switches the active project context."""
        safe_name = "".join([c for c in name if c.isalnum() or c in (" ", "-", "_")]).strip()
        project_path = self.projects_dir / safe_name

        if project_path.exists():
            self.current_project = safe_name
            print(f"[ProjectManager] Switched to project: {safe_name}")
            return True, f"Switched to project '{safe_name}'."
        return False, f"Project '{safe_name}' does not exist."

    def list_projects(self):
        """Returns a list of available projects."""
        return [d.name for d in self.projects_dir.iterdir() if d.is_dir()]

    def get_current_project_path(self):
        return self.projects_dir / self.current_project

    def log_chat(self, sender: str, text: str):
        """Appends a chat message to the current project's history."""
        log_file = self.get_current_project_path() / "chat_history.jsonl"
        entry = {"timestamp": time.time(), "sender": sender, "text": text}
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def save_artifact(self, source_path: str, label: str):
        """Copies a generated artifact to the project's 'artifacts' folder."""
        if not os.path.exists(source_path):
            print(f"[ProjectManager] [ERR] Source file not found: {source_path}")
            return None

        timestamp = int(time.time())
        safe_label = "".join([c for c in label if c.isalnum() or c in (" ", "-", "_")])[:30].strip().replace(" ", "_")
        ext = os.path.splitext(source_path)[1] or ".bin"
        filename = f"{timestamp}_{safe_label}{ext}"

        dest_path = self.get_current_project_path() / "artifacts" / filename

        try:
            shutil.copy2(source_path, dest_path)
            print(f"[ProjectManager] Saved artifact to: {dest_path}")
            return str(dest_path)
        except Exception as e:
            print(f"[ProjectManager] [ERR] Failed to save artifact: {e}")
            return None

    def get_project_context(self, max_file_size: int = 10000) -> str:
        """
        Gathers context about the current project for the AI.
        Lists all files and reads text file contents (up to max_file_size bytes).
        """
        project_path = self.get_current_project_path()
        if not project_path.exists():
            return f"Project '{self.current_project}' does not exist."

        context_lines = [f"=== Project Context: '{self.current_project}' ==="]
        context_lines.append(f"Project directory: {project_path}")
        context_lines.append("")

        meta = self._load_json(project_path / "meta.json", {})
        if meta:
            context_lines.append("Meta:")
            for key, value in meta.items():
                context_lines.append(f"- {key}: {value}")
            context_lines.append("")

        tasks = self._load_json(project_path / "tasks.json", [])
        if tasks:
            context_lines.append(f"Tasks ({len(tasks)}):")
            for t in tasks[:20]:
                context_lines.append(f"- [{t.get('status','todo')}] {t.get('title')} (id: {t.get('id')})")
            context_lines.append("")

        resources = self._load_json(project_path / "resources.json", [])
        if resources:
            context_lines.append(f"Resources ({len(resources)}):")
            for r in resources[:20]:
                context_lines.append(f"- {r.get('title')} ({r.get('type','link')}): {r.get('link','')}")
            context_lines.append("")

        # List all files recursively (excluding our managed JSON files)
        all_files = []
        for root, dirs, files in os.walk(project_path):
            for f in files:
                rel_path = os.path.relpath(os.path.join(root, f), project_path)
                if rel_path in {"meta.json", "tasks.json", "resources.json", "journal.jsonl"}:
                    continue
                all_files.append(rel_path)

        if not all_files:
            context_lines.append("(No additional files in project yet)")
        else:
            context_lines.append(f"Files ({len(all_files)} total):")
            for f in all_files:
                context_lines.append(f"  - {f}")

        context_lines.append("")

        text_extensions = {".txt", ".py", ".js", ".jsx", ".ts", ".tsx", ".json", ".md", ".html", ".css", ".jsonl"}
        for rel_path in all_files:
            ext = os.path.splitext(rel_path)[1].lower()
            if ext not in text_extensions:
                continue

            full_path = project_path / rel_path
            try:
                file_size = full_path.stat().st_size
                if file_size > max_file_size:
                    context_lines.append(f"--- {rel_path} (too large: {file_size} bytes, skipped) ---")
                    continue
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                context_lines.append(f"--- {rel_path} ---")
                context_lines.append(content)
                context_lines.append("")
            except Exception as e:
                context_lines.append(f"--- {rel_path} (error reading: {e}) ---")

        return "\n".join(context_lines)

    def get_recent_chat_history(self, limit: int = 10):
        """Returns the last 'limit' chat messages from history."""
        log_file = self.get_current_project_path() / "chat_history.jsonl"
        if not log_file.exists():
            return []

        try:
            with open(log_file, "r", encoding="utf-8") as f:
                lines = f.readlines()

            history = []
            for line in lines[-limit:]:
                try:
                    entry = json.loads(line)
                    history.append(entry)
                except json.JSONDecodeError:
                    continue
            return history
        except Exception as e:
            print(f"[ProjectManager] [ERR] Failed to read chat history: {e}")
            return []

    # --- Business project helpers ---
    def get_meta(self, name: Optional[str] = None) -> Dict[str, Any]:
        project_path = self._project_path(name)
        return self._load_json(project_path / "meta.json", {})

    def update_meta(self, updates: Dict[str, Any], name: Optional[str] = None) -> Dict[str, Any]:
        project_path = self._project_path(name)
        meta = self._load_json(project_path / "meta.json", {})
        meta.update({k: v for k, v in updates.items() if v is not None})
        self._save_json(project_path / "meta.json", meta)
        return meta

    def set_repo(self, repo_url: str, name: Optional[str] = None) -> Dict[str, Any]:
        return self.update_meta({"repo_url": repo_url}, name=name)

    def list_tasks(self, name: Optional[str] = None) -> List[Dict[str, Any]]:
        project_path = self._project_path(name)
        return self._load_json(project_path / "tasks.json", [])

    def add_task(
        self,
        title: str,
        status: str = "todo",
        owner: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        notes: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Dict[str, Any]:
        project_path = self._project_path(name)
        tasks = self._load_json(project_path / "tasks.json", [])
        task = {
            "id": str(uuid.uuid4()),
            "title": title,
            "status": status,
            "owner": owner,
            "due_date": due_date,
            "tags": tags or [],
            "notes": notes,
            "created_at": time.time(),
            "updated_at": time.time(),
        }
        tasks.append(task)
        self._save_json(project_path / "tasks.json", tasks)
        return task

    def update_task(self, task_id: str, updates: Dict[str, Any], name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        project_path = self._project_path(name)
        tasks = self._load_json(project_path / "tasks.json", [])
        updated = None
        for t in tasks:
            if t.get("id") == task_id:
                t.update({k: v for k, v in updates.items() if v is not None})
                t["updated_at"] = time.time()
                updated = t
                break
        self._save_json(project_path / "tasks.json", tasks)
        return updated

    def list_resources(self, name: Optional[str] = None) -> List[Dict[str, Any]]:
        project_path = self._project_path(name)
        return self._load_json(project_path / "resources.json", [])

    def add_resource(
        self,
        title: str,
        link: str,
        resource_type: str = "link",
        note: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Dict[str, Any]:
        project_path = self._project_path(name)
        resources = self._load_json(project_path / "resources.json", [])
        resource = {
            "id": str(uuid.uuid4()),
            "title": title,
            "link": link,
            "type": resource_type,
            "note": note,
            "created_at": time.time(),
        }
        resources.append(resource)
        self._save_json(project_path / "resources.json", resources)
        return resource

    def add_journal_entry(self, entry: str, tags: Optional[List[str]] = None, name: Optional[str] = None):
        project_path = self._project_path(name)
        journal_file = project_path / "journal.jsonl"
        payload = {"timestamp": time.time(), "entry": entry, "tags": tags or []}
        with open(journal_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload) + "\n")
        return payload

    def list_journal_entries(self, limit: int = 20, name: Optional[str] = None) -> List[Dict[str, Any]]:
        project_path = self._project_path(name)
        journal_file = project_path / "journal.jsonl"
        if not journal_file.exists():
            return []
        with open(journal_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        entries = []
        for line in lines[-limit:]:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return entries

    def dashboard(self, name: Optional[str] = None) -> Dict[str, Any]:
        project_path = self._project_path(name)
        meta = self._load_json(project_path / "meta.json", {})
        tasks = self._load_json(project_path / "tasks.json", [])
        resources = self._load_json(project_path / "resources.json", [])
        journal = self.list_journal_entries(limit=10, name=name)
        status_counts = {}
        for t in tasks:
            status_counts[t.get("status", "todo")] = status_counts.get(t.get("status", "todo"), 0) + 1

        return {
            "project": meta.get("name", name or self.current_project),
            "meta": meta,
            "tasks": tasks,
            "resources": resources,
            "journal": journal,
            "status_counts": status_counts,
        }

    def get_repo_path(self, name: Optional[str] = None) -> Optional[Path]:
        meta = self.get_meta(name)
        repo_url = meta.get("repo_url")
        if not repo_url:
            return None
        candidate = Path(repo_url).expanduser()
        if candidate.exists():
            return candidate
        return None

    # --- helpers ---
    def _project_path(self, name: Optional[str] = None) -> Path:
        project_name = name or self.current_project
        return self.projects_dir / project_name

    def _load_json(self, path: Path, default: Any):
        if not path.exists():
            return default
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default

    def _save_json(self, path: Path, data: Any):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
