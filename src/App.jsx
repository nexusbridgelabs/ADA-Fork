import React, { useEffect, useMemo, useState } from 'react';

const API_BASE = 'http://localhost:8000';

async function fetchJson(path, options = {}) {
    const res = await fetch(`${API_BASE}${path}`, {
        headers: { 'Content-Type': 'application/json' },
        ...options,
    });
    if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `Request failed: ${res.status}`);
    }
    return res.json();
}

const statusPillClasses = {
    planning: 'bg-sky-900 text-sky-100 border border-sky-500/40',
    active: 'bg-emerald-900 text-emerald-100 border border-emerald-500/40',
    blocked: 'bg-rose-900 text-rose-100 border border-rose-500/40',
    done: 'bg-slate-800 text-slate-100 border border-slate-500/40',
    todo: 'bg-slate-800 text-slate-100 border border-slate-500/40',
};

function Pill({ label, tone = 'planning' }) {
    return <span className={`px-2 py-1 rounded-full text-xs font-semibold ${statusPillClasses[tone] || statusPillClasses.planning}`}>{label}</span>;
}

function Card({ title, action, children }) {
    return (
        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-5 shadow-xl backdrop-blur">
            <div className="flex items-center justify-between mb-3">
                <h2 className="text-slate-100 font-semibold tracking-wide">{title}</h2>
                {action}
            </div>
            {children}
        </div>
    );
}

export default function App() {
    const [projects, setProjects] = useState([]);
    const [currentProject, setCurrentProject] = useState('');
    const [dashboard, setDashboard] = useState(null);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const [newProject, setNewProject] = useState({ name: '', scope: '', repo_url: '' });
    const [taskForm, setTaskForm] = useState({ title: '', status: 'todo', owner: '', due_date: '', tags: '', notes: '' });
    const [resourceForm, setResourceForm] = useState({ title: '', link: '', type: 'link', note: '' });
    const [journalEntry, setJournalEntry] = useState('');
    const [journalTags, setJournalTags] = useState('');
    const [metaForm, setMetaForm] = useState({ scope: '', status: '', tags: '', guidelines: '', repo_url: '' });
    const [gitStatus, setGitStatus] = useState('');

    useEffect(() => {
        loadProjects();
    }, []);

    const sortedTasks = useMemo(() => {
        if (!dashboard?.tasks) return [];
        const order = { blocked: 0, active: 1, todo: 2, planning: 3, done: 4 };
        return [...dashboard.tasks].sort((a, b) => (order[a.status] ?? 5) - (order[b.status] ?? 5));
    }, [dashboard]);

    async function loadProjects() {
        setError('');
        try {
            const data = await fetchJson('/projects');
            setProjects(data.projects || []);
            const current = data.current || data.projects?.[0] || '';
            setCurrentProject(current);
            if (current) {
                await loadDashboard(current);
            }
        } catch (err) {
            setError(err.message);
        }
    }

    async function loadDashboard(name) {
        setError('');
        setLoading(true);
        try {
            const data = await fetchJson(`/projects/${encodeURIComponent(name)}/dashboard`);
            setDashboard(data);
            setMetaForm({
                scope: data.meta?.scope || '',
                status: data.meta?.status || '',
                tags: (data.meta?.tags || []).join(', '),
                guidelines: (data.meta?.guidelines || []).join('\n'),
                repo_url: data.meta?.repo_url || '',
            });
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    async function handleCreateProject(e) {
        e.preventDefault();
        if (!newProject.name.trim()) return;
        setError('');
        try {
            await fetchJson('/projects', { method: 'POST', body: JSON.stringify(newProject) });
            setNewProject({ name: '', scope: '', repo_url: '' });
            await loadProjects();
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleSwitchProject(name) {
        setError('');
        try {
            await fetchJson('/projects/switch', { method: 'POST', body: JSON.stringify({ name }) });
            setCurrentProject(name);
            await loadDashboard(name);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleAddTask(e) {
        e.preventDefault();
        if (!taskForm.title.trim()) return;
        setError('');
        try {
            await fetchJson('/tasks', {
                method: 'POST',
                body: JSON.stringify({
                    ...taskForm,
                    tags: taskForm.tags ? taskForm.tags.split(',').map((t) => t.trim()).filter(Boolean) : [],
                }),
            });
            setTaskForm({ title: '', status: 'todo', owner: '', due_date: '', tags: '', notes: '' });
            await loadDashboard(currentProject);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleUpdateTaskStatus(taskId, status) {
        setError('');
        try {
            await fetchJson(`/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify({ status, project: currentProject }) });
            await loadDashboard(currentProject);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleAddResource(e) {
        e.preventDefault();
        if (!resourceForm.title.trim() || !resourceForm.link.trim()) return;
        setError('');
        try {
            await fetchJson('/resources', { method: 'POST', body: JSON.stringify(resourceForm) });
            setResourceForm({ title: '', link: '', type: 'link', note: '' });
            await loadDashboard(currentProject);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleAddJournal(e) {
        e.preventDefault();
        if (!journalEntry.trim()) return;
        setError('');
        try {
            await fetchJson('/journal', {
                method: 'POST',
                body: JSON.stringify({ entry: journalEntry, tags: journalTags ? journalTags.split(',').map((t) => t.trim()).filter(Boolean) : [] }),
            });
            setJournalEntry('');
            setJournalTags('');
            await loadDashboard(currentProject);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleUpdateMeta(e) {
        e.preventDefault();
        setError('');
        try {
            await fetchJson('/projects/meta', {
                method: 'PATCH',
                body: JSON.stringify({
                    scope: metaForm.scope,
                    status: metaForm.status || undefined,
                    tags: metaForm.tags ? metaForm.tags.split(',').map((t) => t.trim()).filter(Boolean) : [],
                    guidelines: metaForm.guidelines
                        ? metaForm.guidelines
                              .split('\n')
                              .map((g) => g.trim())
                              .filter(Boolean)
                        : [],
                    repo_url: metaForm.repo_url || undefined,
                }),
            });
            await loadDashboard(currentProject);
        } catch (err) {
            setError(err.message);
        }
    }

    async function handleGitAction(action) {
        setError('');
        setGitStatus('');
        try {
            const data = await fetchJson(`/git/${action}`, { method: 'POST', body: JSON.stringify({ project: currentProject }) });
            setGitStatus(data.result || 'OK');
        } catch (err) {
            setError(err.message);
        }
    }

    const meta = dashboard?.meta || {};
    const statusCounts = dashboard?.status_counts || {};

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
            <div className="max-w-6xl mx-auto py-10 px-6 space-y-8">
                <header className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                        <p className="text-sm text-slate-400">Business Project Console</p>
                        <h1 className="text-3xl font-semibold text-white">Ada Workspace</h1>
                        {currentProject && <p className="text-sm text-slate-400 mt-1">Current project: {currentProject}</p>}
                    </div>
                    <div className="flex items-center gap-3">
                        {meta.status && <Pill label={meta.status} tone={meta.status} />}
                        {loading && <span className="text-xs text-slate-400">Syncing…</span>}
                    </div>
                </header>

                {error && <div className="bg-rose-900/40 border border-rose-700 text-rose-100 px-4 py-2 rounded-lg">{error}</div>}
                {gitStatus && <div className="bg-emerald-900/30 border border-emerald-700 text-emerald-100 px-4 py-2 rounded-lg">{gitStatus}</div>}

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div className="space-y-4">
                        <Card title="Projects">
                            <div className="space-y-2">
                                {(projects || []).map((name) => (
                                    <button
                                        key={name}
                                        onClick={() => handleSwitchProject(name)}
                                        className={`w-full text-left px-3 py-2 rounded-lg border transition ${
                                            name === currentProject ? 'border-emerald-500 bg-emerald-900/30 text-emerald-100' : 'border-slate-800 hover:border-slate-600'
                                        }`}
                                    >
                                        {name}
                                    </button>
                                ))}
                                {!projects?.length && <p className="text-sm text-slate-500">No projects yet.</p>}
                            </div>
                        </Card>

                        <Card title="New Project">
                            <form className="space-y-3" onSubmit={handleCreateProject}>
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Name" value={newProject.name} onChange={(e) => setNewProject({ ...newProject, name: e.target.value })} />
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Scope / goal" value={newProject.scope} onChange={(e) => setNewProject({ ...newProject, scope: e.target.value })} />
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Repo URL (optional)" value={newProject.repo_url} onChange={(e) => setNewProject({ ...newProject, repo_url: e.target.value })} />
                                <button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg py-2 text-sm font-semibold">
                                    Create & Switch
                                </button>
                            </form>
                        </Card>
                    </div>

                    <div className="lg:col-span-2 space-y-4">
                        <Card
                            title="Project Overview"
                            action={
                                meta.repo_url ? (
                                    <a className="text-emerald-300 text-sm underline" href={meta.repo_url} target="_blank" rel="noreferrer">
                                        Open Repo
                                    </a>
                                ) : null
                            }
                        >
                            <div className="space-y-2 text-sm text-slate-300">
                                <div className="flex gap-2 items-center">
                                    <span className="text-slate-400 w-24">Scope</span>
                                    <p className="flex-1">{meta.scope || 'Not set yet.'}</p>
                                </div>
                                <div className="flex gap-2 items-center">
                                    <span className="text-slate-400 w-24">Tags</span>
                                    <div className="flex flex-wrap gap-2">
                                        {(meta.tags || []).map((t) => (
                                            <Pill key={t} label={t} tone="planning" />
                                        ))}
                                        {!meta.tags?.length && <span className="text-slate-500">—</span>}
                                    </div>
                                </div>
                                <div className="flex gap-2 items-start">
                                    <span className="text-slate-400 w-24">Guidelines</span>
                                    <div className="space-y-1">
                                        {(meta.guidelines || []).map((g, idx) => (
                                            <div key={idx} className="text-slate-200">
                                                • {g}
                                            </div>
                                        ))}
                                        {!meta.guidelines?.length && <span className="text-slate-500">Capture coding rules, review checklists, or business constraints here.</span>}
                                    </div>
                                </div>
                            </div>
                        </Card>

                        <Card title="Update Meta / Repo">
                            <form className="space-y-3" onSubmit={handleUpdateMeta}>
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Scope" value={metaForm.scope} onChange={(e) => setMetaForm({ ...metaForm, scope: e.target.value })} />
                                <select className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" value={metaForm.status} onChange={(e) => setMetaForm({ ...metaForm, status: e.target.value })}>
                                    <option value="">(set status)</option>
                                    <option value="planning">planning</option>
                                    <option value="active">active</option>
                                    <option value="blocked">blocked</option>
                                    <option value="done">done</option>
                                </select>
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Repo URL or local path" value={metaForm.repo_url} onChange={(e) => setMetaForm({ ...metaForm, repo_url: e.target.value })} />
                                <input className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Tags (comma separated)" value={metaForm.tags} onChange={(e) => setMetaForm({ ...metaForm, tags: e.target.value })} />
                                <textarea className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" rows={3} placeholder="Guidelines (one per line)" value={metaForm.guidelines} onChange={(e) => setMetaForm({ ...metaForm, guidelines: e.target.value })} />
                                <div className="flex flex-wrap gap-2 items-center">
                                    <button type="submit" className="px-4 py-2 bg-slate-200 text-slate-900 rounded-lg text-sm font-semibold hover:bg-white">
                                        Save Meta
                                    </button>
                                    <button type="button" className="px-3 py-2 bg-slate-800 border border-slate-600 rounded-lg text-sm hover:border-slate-400" onClick={() => handleGitAction('status')}>
                                        Git Status
                                    </button>
                                    <button type="button" className="px-3 py-2 bg-slate-800 border border-slate-600 rounded-lg text-sm hover:border-slate-400" onClick={() => handleGitAction('pull')}>
                                        Git Pull
                                    </button>
                                </div>
                            </form>
                        </Card>

                        <Card title="Tasks" action={<span className="text-slate-400 text-xs">Open: {statusCounts.todo ?? 0} / Blocked: {statusCounts.blocked ?? 0}</span>}>
                            <form className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4" onSubmit={handleAddTask}>
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Task title" value={taskForm.title} onChange={(e) => setTaskForm({ ...taskForm, title: e.target.value })} />
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Owner" value={taskForm.owner} onChange={(e) => setTaskForm({ ...taskForm, owner: e.target.value })} />
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Due date" value={taskForm.due_date} onChange={(e) => setTaskForm({ ...taskForm, due_date: e.target.value })} />
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Tags (comma separated)" value={taskForm.tags} onChange={(e) => setTaskForm({ ...taskForm, tags: e.target.value })} />
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm md:col-span-2" placeholder="Notes" value={taskForm.notes} onChange={(e) => setTaskForm({ ...taskForm, notes: e.target.value })} />
                                <div className="flex items-center gap-2 md:col-span-2">
                                    <select className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" value={taskForm.status} onChange={(e) => setTaskForm({ ...taskForm, status: e.target.value })}>
                                        <option value="todo">todo</option>
                                        <option value="active">active</option>
                                        <option value="blocked">blocked</option>
                                        <option value="done">done</option>
                                    </select>
                                    <button type="submit" className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 rounded-lg text-white text-sm font-semibold">
                                        Add Task
                                    </button>
                                </div>
                            </form>

                            <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
                                {sortedTasks.map((task) => (
                                    <div key={task.id} className="flex items-start justify-between bg-slate-800/60 border border-slate-700 rounded-lg px-3 py-2">
                                        <div>
                                            <div className="flex items-center gap-2">
                                                <Pill label={task.status || 'todo'} tone={task.status} />
                                                <span className="font-semibold text-slate-100">{task.title}</span>
                                            </div>
                                            <div className="text-xs text-slate-400 mt-1">
                                                {[task.owner, task.due_date].filter(Boolean).join(' • ') || 'Unassigned'}
                                            </div>
                                            {task.notes && <div className="text-sm text-slate-200 mt-1">{task.notes}</div>}
                                        </div>
                                        <div className="flex gap-2">
                                            {['active', 'blocked', 'done'].map((status) => (
                                                <button key={status} className="text-xs px-2 py-1 bg-slate-900 border border-slate-700 rounded hover:border-slate-500" onClick={() => handleUpdateTaskStatus(task.id, status)}>
                                                    {status}
                                                </button>
                                            ))}
                                        </div>
                                    </div>
                                ))}
                                {!sortedTasks.length && <p className="text-sm text-slate-500">No tasks yet.</p>}
                            </div>
                        </Card>

                        <Card title="Resources">
                            <form className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4" onSubmit={handleAddResource}>
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Title" value={resourceForm.title} onChange={(e) => setResourceForm({ ...resourceForm, title: e.target.value })} />
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Link or path" value={resourceForm.link} onChange={(e) => setResourceForm({ ...resourceForm, link: e.target.value })} />
                                <select className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" value={resourceForm.type} onChange={(e) => setResourceForm({ ...resourceForm, type: e.target.value })}>
                                    <option value="link">link</option>
                                    <option value="repo">repo</option>
                                    <option value="doc">doc</option>
                                    <option value="contact">contact</option>
                                    <option value="asset">asset</option>
                                </select>
                                <input className="bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Note (optional)" value={resourceForm.note} onChange={(e) => setResourceForm({ ...resourceForm, note: e.target.value })} />
                                <button type="submit" className="md:col-span-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg text-white text-sm font-semibold">
                                    Add Resource
                                </button>
                            </form>
                            <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                                {(dashboard?.resources || []).map((res) => (
                                    <div key={res.id} className="bg-slate-800/60 border border-slate-700 rounded-lg px-3 py-2">
                                        <div className="flex items-center gap-2">
                                            <Pill label={res.type || 'link'} tone="planning" />
                                            <span className="font-semibold text-slate-100">{res.title}</span>
                                        </div>
                                        <div className="text-xs text-emerald-300 truncate">{res.link}</div>
                                        {res.note && <div className="text-sm text-slate-200">{res.note}</div>}
                                    </div>
                                ))}
                                {!dashboard?.resources?.length && <p className="text-sm text-slate-500">No resources logged.</p>}
                            </div>
                        </Card>

                        <Card title="Journal">
                            <form className="space-y-3 mb-4" onSubmit={handleAddJournal}>
                                <textarea className="w-full bg-slate-800/70 rounded-lg px-3 py-2 text-sm" rows={3} placeholder="Capture progress, blockers, or decisions..." value={journalEntry} onChange={(e) => setJournalEntry(e.target.value)} />
                                <div className="flex items-center gap-2">
                                    <input className="flex-1 bg-slate-800/70 rounded-lg px-3 py-2 text-sm" placeholder="Tags (comma separated)" value={journalTags} onChange={(e) => setJournalTags(e.target.value)} />
                                    <button type="submit" className="px-4 py-2 bg-slate-200 text-slate-900 rounded-lg text-sm font-semibold hover:bg-white">
                                        Log Entry
                                    </button>
                                </div>
                            </form>
                            <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                                {(dashboard?.journal || []).map((entry, idx) => (
                                    <div key={`${entry.timestamp}-${idx}`} className="bg-slate-800/60 border border-slate-700 rounded-lg px-3 py-2">
                                        <div className="text-xs text-slate-400">{new Date(entry.timestamp * 1000).toLocaleString()}</div>
                                        <div className="text-sm text-slate-100">{entry.entry}</div>
                                        <div className="flex gap-2 mt-1 flex-wrap">
                                            {(entry.tags || []).map((t) => (
                                                <Pill key={t} label={t} tone="done" />
                                            ))}
                                        </div>
                                    </div>
                                ))}
                                {!dashboard?.journal?.length && <p className="text-sm text-slate-500">No journal entries yet.</p>}
                            </div>
                        </Card>
                    </div>
                </div>
            </div>
        </div>
    );
}
