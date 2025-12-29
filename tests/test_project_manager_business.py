from pathlib import Path

from project_manager import ProjectManager


def test_create_project_and_seed_files(tmp_path):
    pm = ProjectManager(tmp_path)
    created, msg = pm.create_project("Acme", meta={"scope": "Pilot", "repo_url": "https://github.com/example/acme"})
    assert created is True
    assert "Acme" in msg

    path = pm.projects_dir / "Acme"
    assert (path / "meta.json").exists()
    meta = pm.get_meta("Acme")
    assert meta["scope"] == "Pilot"
    assert meta["repo_url"] == "https://github.com/example/acme"


def test_add_task_resource_and_journal(tmp_path):
    pm = ProjectManager(tmp_path)
    pm.create_project("Build")
    pm.switch_project("Build")

    task = pm.add_task("Set up repo", owner="Ada", tags=["infra"])
    assert task["title"] == "Set up repo"
    assert task["status"] == "todo"

    updated = pm.update_task(task["id"], {"status": "active", "notes": "Waiting on access"})
    assert updated["status"] == "active"
    assert "Waiting" in updated["notes"]

    resource = pm.add_resource("Repo", "https://github.com/example/build", resource_type="repo")
    assert resource["type"] == "repo"

    entry = pm.add_journal_entry("Kickoff complete", tags=["milestone"])
    assert entry["entry"] == "Kickoff complete"

    dash = pm.dashboard()
    assert dash["status_counts"]["active"] == 1
    assert dash["resources"][0]["title"] == "Repo"
    assert dash["journal"][0]["entry"] == "Kickoff complete"
