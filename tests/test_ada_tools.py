import sys
from pathlib import Path

import pytest

pytest.importorskip("cv2")
pytest.importorskip("pyaudio")

BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from ada import create_project_tool, list_projects_tool, switch_project_tool, tools  # noqa: E402
from tools import add_resource_tool, add_task_tool, git_pull_tool, git_status_tool, log_journal_tool, set_repo_tool, update_meta_tool, update_task_tool, write_file_tool  # noqa: E402


def test_tool_registry_contains_business_tools():
    fn_names = [fn["name"] for fn in tools[0]["function_declarations"]]
    for expected in ["add_task", "update_task", "add_resource", "log_journal", "set_repo", "update_project_meta", "git_status", "git_pull"]:
        assert expected in fn_names


def test_create_project_tool_shape():
    assert create_project_tool["name"] == "create_project"
    props = create_project_tool["parameters"]["properties"]
    assert "scope" in props and "repo_url" in props


def test_write_file_tool_kept_for_repo_workflow():
    assert write_file_tool["name"] == "write_file"
    assert "path" in write_file_tool["parameters"]["properties"]
