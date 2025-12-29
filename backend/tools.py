write_file_tool = {
    "name": "write_file",
    "description": "Writes content to a file at the specified path. Overwrites if exists.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {
                "type": "STRING",
                "description": "The path of the file to write to."
            },
            "content": {
                "type": "STRING",
                "description": "The content to write to the file."
            }
        },
        "required": ["path", "content"]
    }
}

read_directory_tool = {
    "name": "read_directory",
    "description": "Lists the contents of a directory.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {
                "type": "STRING",
                "description": "The path of the directory to list."
            }
        },
        "required": ["path"]
    }
}

read_file_tool = {
    "name": "read_file",
    "description": "Reads the content of a file.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {
                "type": "STRING",
                "description": "The path of the file to read."
            }
        },
        "required": ["path"]
    }
}

add_task_tool = {
    "name": "add_task",
    "description": "Create a task for the current project. Use for backlog items, action items, or follow-ups.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "title": {"type": "STRING"},
            "status": {"type": "STRING", "description": "Status such as todo, active, blocked, done."},
            "owner": {"type": "STRING", "description": "Person responsible or team name."},
            "due_date": {"type": "STRING", "description": "ISO date or short text due date."},
            "tags": {"type": "ARRAY", "items": {"type": "STRING"}},
            "notes": {"type": "STRING"}
        },
        "required": ["title"]
    }
}

update_task_tool = {
    "name": "update_task",
    "description": "Update an existing task's status, title, owner, due date, tags, or notes.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "task_id": {"type": "STRING"},
            "title": {"type": "STRING"},
            "status": {"type": "STRING"},
            "owner": {"type": "STRING"},
            "due_date": {"type": "STRING"},
            "tags": {"type": "ARRAY", "items": {"type": "STRING"}},
            "notes": {"type": "STRING"}
        },
        "required": ["task_id"]
    }
}

add_resource_tool = {
    "name": "add_resource",
    "description": "Record a resource for the current project (repo link, doc, contact, note).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "title": {"type": "STRING"},
            "link": {"type": "STRING", "description": "URL or path"},
            "type": {"type": "STRING", "description": "link, repo, doc, contact, asset"},
            "note": {"type": "STRING"}
        },
        "required": ["title", "link"]
    }
}

log_journal_tool = {
    "name": "log_journal",
    "description": "Append a progress/journal entry for the current project.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "entry": {"type": "STRING"},
            "tags": {"type": "ARRAY", "items": {"type": "STRING"}}
        },
        "required": ["entry"]
    }
}

set_repo_tool = {
    "name": "set_repo",
    "description": "Link a GitHub or local repository to the current project.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "repo_url": {"type": "STRING", "description": "HTTPS URL or local path."}
        },
        "required": ["repo_url"]
    }
}

update_meta_tool = {
    "name": "update_project_meta",
    "description": "Update project scope, status, guidelines, or tags.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "scope": {"type": "STRING"},
            "status": {"type": "STRING"},
            "guidelines": {"type": "ARRAY", "items": {"type": "STRING"}},
            "tags": {"type": "ARRAY", "items": {"type": "STRING"}}
        },
        "required": []
    }
}

git_status_tool = {
    "name": "git_status",
    "description": "Show git status for the linked repo (meta.repo_url must be a local path).",
    "parameters": {"type": "OBJECT", "properties": {}}
}

git_pull_tool = {
    "name": "git_pull",
    "description": "Run git pull for the linked repo (meta.repo_url must be a local path).",
    "parameters": {"type": "OBJECT", "properties": {}}
}

tools_list = [{"function_declarations": [
    add_task_tool,
    update_task_tool,
    add_resource_tool,
    log_journal_tool,
    set_repo_tool,
    update_meta_tool,
    git_status_tool,
    git_pull_tool,
    write_file_tool,
    read_directory_tool,
    read_file_tool
]}]
