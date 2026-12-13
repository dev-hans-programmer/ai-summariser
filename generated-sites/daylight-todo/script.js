(() => {
  const STORAGE_KEY = 'daylight-tasks-v1';
  const list = document.getElementById('taskList');
  const input = document.getElementById('taskInput');
  const form = document.getElementById('addForm');
  const emptyState = document.getElementById('emptyState');
  const filterButtons = [...document.querySelectorAll('.nav-item')];
  let activeFilter = 'all';
  let toastTimer;

  function loadTasks() {
    try {
      const value = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
      return Array.isArray(value) ? value.filter(task => task && typeof task.text === 'string' && task.id) : [];
    } catch { return []; }
  }
  let tasks = loadTasks();
  const save = () => {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks)); }
    catch { showToast('Could not save tasks on this device'); }
  };
  const safeText = value => String(value).trim();

  function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2200);
  }

  function updateDate() {
    const now = new Date();
    document.getElementById('dateLabel').textContent = new Intl.DateTimeFormat(undefined, { weekday: 'short', month: 'short', day: 'numeric' }).format(now);
  }

  function visibleTasks() {
    if (activeFilter === 'active') return tasks.filter(task => !task.done);
    if (activeFilter === 'completed') return tasks.filter(task => task.done);
    return tasks;
  }

  function updateSummary() {
    const completed = tasks.filter(task => task.done).length;
    const active = tasks.length - completed;
    const percent = tasks.length ? Math.round(completed / tasks.length * 100) : 0;
    document.getElementById('allCount').textContent = tasks.length;
    document.getElementById('activeCount').textContent = active;
    document.getElementById('completedCount').textContent = completed;
    document.getElementById('taskTotal').textContent = visibleTasks().length;
    document.getElementById('progressText').innerHTML = `${percent}<span>%</span>`;
    document.getElementById('progressFill').style.width = `${percent}%`;
    document.getElementById('progressCaption').textContent = tasks.length === 0 ? 'A new day, a clean slate.' : percent === 100 ? 'Look at you, getting it done!' : `${completed} of ${tasks.length} ${tasks.length === 1 ? 'task' : 'tasks'} complete`;
    document.getElementById('remainingLabel').textContent = active === 0 ? (tasks.length ? 'Everything is all caught up' : 'Nothing waiting on you') : `${active} ${active === 1 ? 'task' : 'tasks'} still in progress`;
    document.getElementById('toggleAll').innerHTML = active === 0 && tasks.length ? '<span class="mini-check">↶</span> Uncheck all' : '<span class="mini-check">✓</span> Complete all';
    document.getElementById('clearCompleted').hidden = completed === 0;
    const titles = { all: ['Your tasks', 'Make room for what matters.'], active: ['In progress', 'Keep your focus on the next step.'], completed: ['Completed', 'Look at everything you’ve made happen.'] };
    document.getElementById('listTitle').firstChild.textContent = `${titles[activeFilter][0]} `;
    document.getElementById('listSubtitle').textContent = titles[activeFilter][1];
  }

  function makeIcon(type) {
    if (type === 'edit') return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5 4 4M4 20l4.2-.9L19 8.3a2.1 2.1 0 0 0-3-3L5.2 16.1 4 20Z"/></svg>';
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M10 11v6m4-6v6M6 7l1 13h10l1-13M9 7V4h6v3"/></svg>';
  }

  function startEdit(task, row, textNode) {
    if (row.querySelector('.edit-input')) return;
    const editor = document.createElement('input');
    editor.className = 'edit-input';
    editor.value = task.text;
    editor.maxLength = 120;
    editor.setAttribute('aria-label', 'Edit task');
    textNode.replaceWith(editor);
    editor.focus(); editor.select();
    const finish = commit => {
      if (!editor.isConnected) return;
      const value = safeText(editor.value);
      if (commit && value) { task.text = value; save(); showToast('Task updated'); }
      render();
    };
    editor.addEventListener('keydown', event => {
      if (event.key === 'Enter') { event.preventDefault(); finish(true); }
      if (event.key === 'Escape') finish(false);
    });
    editor.addEventListener('blur', () => finish(true), { once: true });
  }

  function render() {
    updateSummary();
    list.replaceChildren();
    const shown = visibleTasks();
    emptyState.hidden = shown.length > 0;
    if (!shown.length) {
      const copy = activeFilter === 'completed'
        ? ['Nothing checked off just yet.', 'Finish a task and it’ll find a home here.']
        : activeFilter === 'active'
          ? ['All caught up. Lovely.', 'You don’t have anything in progress right now.']
          : ['A little breathing room.', 'Add a task above and make today yours.'];
      document.getElementById('emptyTitle').textContent = copy[0];
      document.getElementById('emptyMessage').textContent = copy[1];
    }
    shown.forEach(task => {
      const row = document.createElement('div');
      row.className = `task-row${task.done ? ' done' : ''}`;
      const check = document.createElement('button');
      check.className = 'task-check'; check.type = 'button';
      check.setAttribute('aria-label', task.done ? `Mark ${task.text} incomplete` : `Complete ${task.text}`);
      check.setAttribute('aria-pressed', String(task.done));
      check.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m3.5 8 3 3 6-6"/></svg>';
      check.addEventListener('click', () => { task.done = !task.done; save(); render(); });
      const text = document.createElement('span'); text.className = 'task-text'; text.textContent = task.text;
      text.title = 'Double-click to edit';
      text.addEventListener('dblclick', () => startEdit(task, row, text));
      const time = document.createElement('span'); time.className = 'task-time'; time.textContent = 'Today';
      const actions = document.createElement('div'); actions.className = 'task-actions';
      const edit = document.createElement('button'); edit.className = 'icon-button'; edit.type = 'button'; edit.innerHTML = makeIcon('edit'); edit.setAttribute('aria-label', `Edit ${task.text}`); edit.title = 'Edit task';
      edit.addEventListener('click', () => startEdit(task, row, text));
      const remove = document.createElement('button'); remove.className = 'icon-button delete'; remove.type = 'button'; remove.innerHTML = makeIcon('delete'); remove.setAttribute('aria-label', `Delete ${task.text}`); remove.title = 'Delete task';
      remove.addEventListener('click', () => { tasks = tasks.filter(item => item.id !== task.id); save(); render(); showToast('Task removed'); });
      actions.append(edit, remove);
      row.append(check, text, time, actions);
      list.append(row);
    });
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    const text = safeText(input.value);
    if (!text) { input.focus(); return; }
    tasks.unshift({ id: (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(16).slice(2)}`, text, done: false, createdAt: Date.now() });
    input.value = '';
    save(); render(); input.focus(); showToast('A good step, added to your day');
  });

  filterButtons.forEach(button => button.addEventListener('click', () => {
    activeFilter = button.dataset.filter;
    filterButtons.forEach(item => { item.classList.toggle('active', item === button); item.setAttribute('aria-current', item === button ? 'page' : 'false'); });
    render();
  }));

  document.getElementById('toggleAll').addEventListener('click', () => {
    if (!tasks.length) { input.focus(); return; }
    const markDone = tasks.some(task => !task.done);
    tasks.forEach(task => { task.done = markDone; });
    save(); render(); showToast(markDone ? 'Everything checked off' : 'Tasks are back in progress');
  });

  document.getElementById('clearCompleted').addEventListener('click', () => {
    const count = tasks.filter(task => task.done).length;
    tasks = tasks.filter(task => !task.done);
    save(); render(); showToast(`${count} completed ${count === 1 ? 'task' : 'tasks'} cleared`);
  });

  updateDate();
  render();
})();