/* ============================================
   AI Task Planner — Full Application Logic
   ============================================ */

const App = {};

/* ─────────────── 1. STATE ─────────────── */
App.state = {
  tasks: [],
  constraints: [],
  user: null,
  calendarUrl: '',
  settings: {
    lang: 'ru',
    energyProfile: 'lark',
    focusFrequency: 3,
    focusTimeStart: '10:00',
    focusTimeEnd: '21:00'
  },
  streak: { count: 5, lastDate: null }
};

/* ─────────────── 2. I18N ─────────────── */
App.i18n = {
  ru: {
    nav_dashboard: 'Дашборд',
    nav_kanban: 'Канбан',
    nav_settings: 'Настройки',
    btn_add_task: 'Добавить задачу',
    btn_add_ai: 'AI обработка',
    btn_save: 'Сохранить',
    btn_cancel: 'Отмена',
    btn_delete: 'Удалить',
    btn_decompose: 'Декомпозировать',
    btn_done: 'Выполнено',
    btn_progress: 'В процессе',
    btn_procrastinate: 'Прокрастинирую',
    btn_copy: 'Копировать',
    lbl_title: 'Название',
    lbl_description: 'Описание',
    lbl_category: 'Категория',
    lbl_priority: 'Приоритет',
    lbl_deadline: 'Дедлайн',
    lbl_duration: 'Длительность (мин)',
    lbl_fixed_time: 'Фиксированное время',
    lbl_streak: 'Огоньки',
    cat_study: 'Учёба',
    cat_sport: 'Спорт',
    cat_home: 'Дом',
    cat_errand: 'Дела',
    cat_work: 'Работа',
    cat_health: 'Здоровье',
    cat_other: 'Другое',
    kanban_todo: 'Сделать',
    kanban_progress: 'В процессе',
    kanban_done: 'Готово',
    kanban_empty: 'Нет задач',
    timeline_free: 'Свободное время',
    timeline_block: 'Блок времени',
    ai_analyzing: 'Анализ контекста...',
    ai_evaluating: 'Поиск лучшего окна...',
    ai_assigning: 'Определение приоритета...',
    ai_generating: 'Создание карточки...',
    toast_task_added: 'Задача добавлена',
    toast_task_updated: 'Задача обновлена',
    toast_task_deleted: 'Задача удалена',
    toast_streak_up: 'Стрик увеличен',
    toast_copied: 'Скопировано',
    settings_lang: 'Язык',
    settings_energy: 'Энергетический профиль',
    settings_energy_desc: 'Определяет оптимальное время для задач',
    settings_lark: 'Жаворонок',
    settings_owl: 'Сова',
    settings_calendar: 'Синхронизация',
    settings_reset: 'Сбросить данные',
    settings_reset_desc: 'Удалить все задачи и настройки',
    settings_focus_desc: 'Периодическая проверка фокуса',
    settings_streak_desc: 'Выполняйте задачи каждый день',
    focus_guard_title: 'Фокус-контроль',
    focus_guard_question: 'Как успехи с задачей',
    modal_add_title: 'Новая задача',
    modal_edit_title: 'Редактировать',
    empty_today: 'На сегодня задач нет. Время отдыхать.',
    greeting_label: 'Добрый день',
    section_timeline: 'Расписание',
    section_tasks: 'Задачи на сегодня',
    section_energy: 'Профиль энергии',
    quick_add_placeholder: 'Быстро добавить задачу...',
    stat_total: 'Всего',
    stat_todo: 'Сделать',
    stat_progress: 'В работе',
    stat_done: 'Готово',
    time_hr: 'ч',
    time_min: 'м',
    voice_listening: 'Говорите...',
    voice_hint: 'Напомни подготовить отчёт к завтрашнему утру'
  },
  en: {
    nav_dashboard: 'Dashboard',
    nav_kanban: 'Kanban',
    nav_settings: 'Settings',
    btn_add_task: 'Add Task',
    btn_add_ai: 'AI Process',
    btn_save: 'Save',
    btn_cancel: 'Cancel',
    btn_delete: 'Delete',
    btn_decompose: 'Break Down',
    btn_done: 'Done',
    btn_progress: 'In Progress',
    btn_procrastinate: 'Procrastinating',
    btn_copy: 'Copy',
    lbl_title: 'Title',
    lbl_description: 'Description',
    lbl_category: 'Category',
    lbl_priority: 'Priority',
    lbl_deadline: 'Deadline',
    lbl_duration: 'Duration (min)',
    lbl_fixed_time: 'Fixed Time',
    lbl_streak: 'Streak',
    cat_study: 'Study',
    cat_sport: 'Sport',
    cat_home: 'Home',
    cat_errand: 'Errand',
    cat_work: 'Work',
    cat_health: 'Health',
    cat_other: 'Other',
    kanban_todo: 'To Do',
    kanban_progress: 'In Progress',
    kanban_done: 'Done',
    kanban_empty: 'No tasks',
    timeline_free: 'Free time',
    timeline_block: 'Time block',
    ai_analyzing: 'Analyzing context...',
    ai_evaluating: 'Finding best slot...',
    ai_assigning: 'Determining priority...',
    ai_generating: 'Generating card...',
    toast_task_added: 'Task added',
    toast_task_updated: 'Task updated',
    toast_task_deleted: 'Task deleted',
    toast_streak_up: 'Streak increased',
    toast_copied: 'Copied',
    settings_lang: 'Language',
    settings_energy: 'Energy Profile',
    settings_energy_desc: 'Determines optimal task scheduling',
    settings_lark: 'Early Bird',
    settings_owl: 'Night Owl',
    settings_calendar: 'Calendar Sync',
    settings_reset: 'Reset Data',
    settings_reset_desc: 'Delete all tasks and settings',
    settings_focus_desc: 'Periodic focus check-ins',
    settings_streak_desc: 'Complete tasks daily to maintain',
    focus_guard_title: 'Focus Guard',
    focus_guard_question: 'How is it going with',
    modal_add_title: 'New Task',
    modal_edit_title: 'Edit Task',
    empty_today: 'No tasks for today. Time to relax.',
    greeting_label: 'Good afternoon',
    section_timeline: 'Schedule',
    section_tasks: 'Today\'s Tasks',
    section_energy: 'Energy Profile',
    quick_add_placeholder: 'Quick add a task...',
    stat_total: 'Total',
    stat_todo: 'To Do',
    stat_progress: 'Active',
    stat_done: 'Done',
    time_hr: 'h',
    time_min: 'm',
    voice_listening: 'Listening...',
    voice_hint: 'Remind me to prepare the report by tomorrow morning'
  }
};

/* ─────────────── 3. QUOTES ─────────────── */
App.quotes = {
  ru: [
    'Откладывая на потом, вы берёте кредит у завтрашнего дня.',
    'Не ждите идеального момента — сделайте этот момент идеальным.',
    'Дисциплина — мост между целями и результатами.',
    'Если это займёт меньше 5 минут — сделайте прямо сейчас.',
    'Ваш фокус определяет вашу реальность.',
    'Успех — это сумма маленьких усилий, повторяющихся каждый день.',
    'Сложная задача становится простой, когда вы начинаете.',
    'Каждый шаг вперёд, даже самый маленький — это прогресс.'
  ],
  en: [
    'By procrastinating, you\'re borrowing from tomorrow.',
    'Don\'t wait for the perfect moment — make this moment perfect.',
    'Discipline is the bridge between goals and achievement.',
    'If it takes less than 5 minutes, do it now.',
    'Your focus determines your reality.',
    'Success is the sum of small efforts, repeated daily.',
    'A hard task becomes easy once you start.',
    'Every step forward, no matter how small, is progress.'
  ]
};

/* ─────────────── 4. API CLIENT ─────────────── */
App.api = {
  token: localStorage.getItem('access_token') || '',
  guestToken: localStorage.getItem('guest_token') || '',

  async req(url, options = {}) {
    const headers = {
      'Content-Type': 'application/json',
      ...(this.token ? { 'Authorization': `Bearer ${this.token}` } : {}),
      ...(options.headers || {})
    };
    try {
      const res = await fetch(url, { ...options, headers });
      if (res.status === 401) {
        this.token = '';
        localStorage.removeItem('access_token');
      }
      return res;
    } catch (e) {
      console.warn('API network error:', e);
      return null;
    }
  },

  async auth() {
    const tg = window.Telegram?.WebApp;
    if (tg?.initData) {
      const res = await this.req('/api/v1/auth/telegram-webapp', {
        method: 'POST',
        body: JSON.stringify({
          initData: tg.initData,
          guest_token: this.guestToken || null
        })
      });
      if (res?.ok) {
        const data = await res.json();
        this.token = data.access_token;
        localStorage.setItem('access_token', this.token);
      }
    } else if (!this.token) {
      const res = await this.req('/api/v1/auth/guest', { method: 'POST' });
      if (res?.ok) {
        const data = await res.json();
        this.token = data.access_token;
        this.guestToken = data.guest_token;
        localStorage.setItem('access_token', this.token);
        localStorage.setItem('guest_token', this.guestToken);
      }
    }

    if (this.token) {
      const meRes = await this.req('/api/v1/auth/me');
      if (meRes?.ok) {
        App.state.user = await meRes.json();
        if (App.state.user.calendar_url) {
          App.state.calendarUrl = App.state.user.calendar_url;
        }
        if (App.state.user.language) {
          App.state.settings.lang = App.state.user.language;
        }
      }
    }
  },

  async fetchTasks() {
    if (!this.token) return false;
    const res = await this.req('/api/v1/tasks');
    if (res?.ok) {
      const tasks = await res.json();
      if (Array.isArray(tasks) && tasks.length > 0) {
        App.state.tasks = tasks.map(t => ({
          id: t.id,
          title: t.title,
          description: t.details || '',
          category: t.type || 'other',
          priority: t.priority || 3,
          duration: t.estimated_minutes || 30,
          fixedTime: t.fixed_time_time || null,
          deadline: t.deadline_date ? `${t.deadline_date} ${t.deadline_time || ''}`.trim() : null,
          status: t.status === 'completed' ? 'done' : (t.status === 'in_progress' ? 'progress' : 'todo'),
          createdAt: t.created_at || new Date().toISOString(),
          completedAt: t.status === 'completed' ? new Date().toISOString() : null
        }));
        App.persist.save();
        return true;
      }
    }
    return false;
  },

  async patchTask(taskId, fields) {
    if (!this.token) return;
    const payload = {};
    if (fields.title !== undefined) payload.title = fields.title;
    if (fields.priority !== undefined) payload.priority = fields.priority;
    if (fields.status !== undefined) {
      payload.status = fields.status === 'done' ? 'completed' : (fields.status === 'progress' ? 'in_progress' : 'created');
    }
    await this.req(`/api/v1/tasks/${taskId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload)
    });
  },

  async deleteTask(taskId) {
    if (!this.token) return;
    await this.req(`/api/v1/tasks/${taskId}`, { method: 'DELETE' });
  },

  async decomposeTask(taskId) {
    if (!this.token) return null;
    const res = await this.req(`/api/v1/tasks/${taskId}/decompose`, { method: 'POST' });
    if (res?.ok) {
      const data = await res.json();
      return data.subtasks || [];
    }
    return null;
  }
};

/* ─────────────── 5. PERSISTENCE ─────────────── */
App.persist = {
  save() {
    try {
      localStorage.setItem('ai-task-planner-state', JSON.stringify(App.state));
    } catch (e) { /* quota exceeded — silent fail */ }
  },
  load() {
    const raw = localStorage.getItem('ai-task-planner-state');
    if (!raw) return;
    try {
      const parsed = JSON.parse(raw);
      App.state.tasks = parsed.tasks || App.state.tasks;
      App.state.constraints = parsed.constraints || App.state.constraints;
      App.state.settings = { ...App.state.settings, ...(parsed.settings || {}) };
      App.state.streak = { ...App.state.streak, ...(parsed.streak || {}) };
    } catch (e) {
      console.warn('State load error:', e);
    }
  }
};

/* ─────────────── 6. TASK CRUD ─────────────── */
App.tasks = {
  _genId() {
    return 'task_' + Date.now().toString(36) + Math.random().toString(36).substr(2, 5);
  },
  add(data) {
    const task = {
      id: this._genId(),
      title: data.title || '',
      description: data.description || '',
      category: data.category || 'other',
      priority: data.priority ?? 3,
      deadline: data.deadline || null,
      duration: data.duration || 30,
      fixedTime: data.fixedTime || null,
      status: 'todo',
      createdAt: new Date().toISOString(),
      completedAt: null,
      isRecurring: !!data.isRecurring,
      recurringPattern: data.recurringPattern || null
    };
    App.state.tasks.push(task);
    App.persist.save();
    App.render.renderAll();
    App.ui.showToast('check-circle', App.t('toast_task_added'));
    return task;
  },
  update(id, changes) {
    const idx = App.state.tasks.findIndex(t => t.id === id);
    if (idx === -1) return;
    App.state.tasks[idx] = { ...App.state.tasks[idx], ...changes };
    App.persist.save();
    App.render.renderAll();
    App.ui.showToast('pencil', App.t('toast_task_updated'));
    App.api.patchTask(id, changes);
  },
  remove(id) {
    App.state.tasks = App.state.tasks.filter(t => t.id !== id);
    App.persist.save();
    App.render.renderAll();
    App.ui.showToast('trash-2', App.t('toast_task_deleted'));
    App.api.deleteTask(id);
  },
  toggleStatus(id) {
    const task = App.state.tasks.find(t => t.id === id);
    if (!task) return;
    if (task.status === 'done') {
      task.status = 'todo';
      task.completedAt = null;
    } else {
      task.status = 'done';
      task.completedAt = new Date().toISOString();
      App.state.streak.count++;
      App.state.streak.lastDate = new Date().toISOString().slice(0, 10);
      App.persist.save();
      App.render.renderAll();
      if (typeof confetti === 'function') {
        confetti({ particleCount: 60, spread: 50, origin: { y: 0.7 }, colors: ['#6366F1', '#22C55E', '#F59E0B'] });
      }
      App.api.patchTask(id, { status: task.status });
      return;
    }
    App.persist.save();
    App.render.renderAll();
    App.api.patchTask(id, { status: task.status });
  },
  moveToStatus(id, status) {
    const task = App.state.tasks.find(t => t.id === id);
    if (!task) return;
    task.status = status;
    if (status === 'done') {
      task.completedAt = new Date().toISOString();
      App.state.streak.count++;
      App.state.streak.lastDate = new Date().toISOString().slice(0, 10);
      if (typeof confetti === 'function') {
        confetti({ particleCount: 40, spread: 40, origin: { y: 0.6 }, colors: ['#6366F1', '#22C55E'] });
      }
    } else {
      task.completedAt = null;
    }
    App.persist.save();
    App.render.renderAll();
    App.api.patchTask(id, { status });
  },
  getByStatus(status) {
    return App.state.tasks.filter(t => t.status === status);
  },
  getToday() {
    return App.state.tasks.filter(t => t.status !== 'cancelled');
  },
  getActive() {
    return App.state.tasks.filter(t => t.status === 'todo' || t.status === 'progress');
  },
  getAll() {
    return App.state.tasks.filter(t => t.status !== 'cancelled');
  }
};

/* ─────────────── 7. TIMELINE ─────────────── */
App.timeline = {
  _timeToMin(t) {
    const [h, m] = t.split(':').map(Number);
    return h * 60 + m;
  },
  _minToTime(m) {
    return `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
  },
  generate() {
    const slots = [];

    // Add constraints
    App.state.constraints.forEach(c => {
      slots.push({
        startTime: c.startTime,
        endTime: c.endTime,
        startMin: this._timeToMin(c.startTime),
        endMin: this._timeToMin(c.endTime),
        type: 'block',
        label: c.name,
        constraint: c
      });
    });

    // Add fixed-time tasks
    App.tasks.getActive().filter(t => t.fixedTime).forEach(t => {
      const startMin = this._timeToMin(t.fixedTime);
      const endMin = startMin + t.duration;
      slots.push({
        startTime: t.fixedTime,
        endTime: this._minToTime(endMin),
        startMin,
        endMin,
        type: 'task',
        label: t.title,
        task: t
      });
    });

    // Sort by start time
    slots.sort((a, b) => a.startMin - b.startMin);

    // Detect free windows between 08:00 and 23:00
    const result = [];
    let cursor = 8 * 60; // Start from 8:00
    const dayEnd = 23 * 60;

    for (const slot of slots) {
      if (slot.startMin < cursor) {
        result.push(slot);
        cursor = Math.max(cursor, slot.endMin);
        continue;
      }
      if (slot.startMin > cursor && cursor < dayEnd) {
        const freeEnd = Math.min(slot.startMin, dayEnd);
        if (freeEnd - cursor >= 15) {
          result.push({
            startTime: this._minToTime(cursor),
            endTime: this._minToTime(freeEnd),
            startMin: cursor,
            endMin: freeEnd,
            type: 'free',
            label: App.t('timeline_free')
          });
        }
      }
      result.push(slot);
      cursor = Math.max(cursor, slot.endMin);
    }

    if (cursor < dayEnd) {
      result.push({
        startTime: this._minToTime(cursor),
        endTime: this._minToTime(dayEnd),
        startMin: cursor,
        endMin: dayEnd,
        type: 'free',
        label: App.t('timeline_free')
      });
    }

    // Place non-fixed active tasks into free windows (greedy by priority desc)
    const unscheduled = App.tasks.getActive()
      .filter(t => !t.fixedTime)
      .sort((a, b) => b.priority - a.priority);

    for (const task of unscheduled) {
      const freeSlotIdx = result.findIndex(s => s.type === 'free' && (s.endMin - s.startMin) >= task.duration);
      if (freeSlotIdx === -1) continue;

      const freeSlot = result[freeSlotIdx];
      const taskEndMin = freeSlot.startMin + task.duration;

      const taskSlot = {
        startTime: freeSlot.startTime,
        endTime: this._minToTime(taskEndMin),
        startMin: freeSlot.startMin,
        endMin: taskEndMin,
        type: 'task',
        label: task.title,
        task
      };

      const newInserts = [taskSlot];
      const remainingFree = freeSlot.endMin - taskEndMin;
      if (remainingFree >= 15) {
        newInserts.push({
          startTime: this._minToTime(taskEndMin),
          endTime: freeSlot.endTime,
          startMin: taskEndMin,
          endMin: freeSlot.endMin,
          type: 'free',
          label: App.t('timeline_free')
        });
      }
      result.splice(freeSlotIdx, 1, ...newInserts);
    }

    return result.filter(s => s.startMin >= 8 * 60);
  }
};

/* ─────────────── 8. KANBAN ─────────────── */
App.kanban = {
  initDragAndDrop() {
    document.querySelectorAll('.kanban-column').forEach(col => {
      col.addEventListener('dragover', e => {
        e.preventDefault();
        col.classList.add('drag-over');
      });
      col.addEventListener('dragleave', () => {
        col.classList.remove('drag-over');
      });
      col.addEventListener('drop', e => {
        e.preventDefault();
        col.classList.remove('drag-over');
        const taskId = e.dataTransfer.getData('text/plain');
        const newStatus = col.dataset.status;
        if (taskId && newStatus) {
          App.tasks.moveToStatus(taskId, newStatus);
        }
      });
    });
  }
};

/* ─────────────── 9. FOCUS GUARD ─────────────── */
App.focusGuard = {
  currentTaskId: null,
  _ensureModal() {
    if (document.getElementById('focus-guard-modal')) return;
    const modal = document.createElement('div');
    modal.id = 'focus-guard-modal';
    modal.className = 'modal-backdrop hidden';
    modal.innerHTML = `
      <div class="modal-content max-w-sm mx-4 text-center">
        <div class="w-12 h-12 mx-auto mb-4 rounded-xl bg-brand-primary/10 flex items-center justify-center">
          <i data-lucide="shield-check" class="w-6 h-6 text-brand-primary"></i>
        </div>
        <h3 class="text-lg font-semibold text-zinc-100 mb-1" data-i18n="focus_guard_title">Фокус-контроль</h3>
        <p class="text-sm text-zinc-400 mb-5">
          <span data-i18n="focus_guard_question">Как успехи с задачей</span>
          "<span id="fg-task-title" class="text-zinc-200"></span>"?
        </p>
        <div id="fg-quote-container" class="hidden text-sm text-zinc-300 italic bg-brand-base/50 border border-brand-border rounded-lg p-3 mb-4"></div>
        <div id="fg-buttons" class="flex flex-col gap-2">
          <button onclick="App.focusGuard.handleDone()" class="w-full py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium transition-colors flex items-center justify-center gap-2">
            <i data-lucide="check-circle" class="w-4 h-4"></i>
            <span data-i18n="btn_done">Выполнено</span>
          </button>
          <button onclick="App.focusGuard.handleProgress()" class="w-full py-2 rounded-lg bg-brand-primary hover:bg-brand-primary-hover text-white text-sm font-medium transition-colors flex items-center justify-center gap-2">
            <i data-lucide="clock" class="w-4 h-4"></i>
            <span data-i18n="btn_progress">В процессе</span>
          </button>
          <button onclick="App.focusGuard.handleProcrastinate()" class="w-full py-2 rounded-lg bg-brand-surface border border-brand-border text-zinc-400 text-sm font-medium hover:border-brand-border-hover transition-colors flex items-center justify-center gap-2">
            <i data-lucide="coffee" class="w-4 h-4"></i>
            <span data-i18n="btn_procrastinate">Прокрастинирую</span>
          </button>
        </div>
        <div id="fg-decompose" class="hidden flex-col gap-2 mt-3">
          <button onclick="App.focusGuard.decompose()" class="w-full py-2 rounded-lg bg-brand-primary hover:bg-brand-primary-hover text-white text-sm font-medium transition-colors flex items-center justify-center gap-2">
            <i data-lucide="list-tree" class="w-4 h-4"></i>
            <span data-i18n="btn_decompose">Декомпозировать</span>
          </button>
          <button onclick="App.focusGuard.close()" class="w-full py-2 rounded-lg bg-brand-surface border border-brand-border text-zinc-400 text-sm font-medium hover:border-brand-border-hover transition-colors">
            <span data-i18n="btn_cancel">Отмена</span>
          </button>
        </div>
      </div>`;
    document.body.appendChild(modal);
  },
  open(taskId) {
    const task = App.state.tasks.find(t => t.id === taskId);
    if (!task) return;
    this.currentTaskId = taskId;
    this._ensureModal();

    document.getElementById('fg-task-title').textContent = task.title;
    document.getElementById('fg-quote-container').classList.add('hidden');
    document.getElementById('fg-buttons').style.display = 'flex';
    document.getElementById('fg-buttons').style.flexDirection = 'column';
    document.getElementById('fg-decompose').style.display = 'none';

    document.getElementById('focus-guard-modal').classList.remove('hidden');
    App.ui.applyLanguage();
    App._refreshIcons();
  },
  close() {
    const m = document.getElementById('focus-guard-modal');
    if (m) m.classList.add('hidden');
    this.currentTaskId = null;
  },
  handleDone() {
    if (this.currentTaskId) {
      App.tasks.moveToStatus(this.currentTaskId, 'done');
      App.ui.showToast('flame', App.t('toast_streak_up'));
    }
    this.close();
  },
  handleProgress() {
    if (this.currentTaskId) {
      const task = App.state.tasks.find(t => t.id === this.currentTaskId);
      if (task) {
        task.duration += 15;
        task.status = 'progress';
        App.persist.save();
        App.render.renderAll();
        App.api.patchTask(task.id, { status: 'progress' });
      }
    }
    this.close();
  },
  handleProcrastinate() {
    document.getElementById('fg-buttons').style.display = 'none';
    const qc = document.getElementById('fg-quote-container');
    qc.textContent = '"' + this.getRandomQuote() + '"';
    qc.classList.remove('hidden');
    document.getElementById('fg-decompose').style.display = 'flex';
    document.getElementById('fg-decompose').style.flexDirection = 'column';
  },
  async decompose() {
    if (this.currentTaskId) {
      const parent = App.state.tasks.find(t => t.id === this.currentTaskId);
      if (parent) {
        // Try backend decompose first
        const subtaskIds = await App.api.decomposeTask(parent.id);
        if (!subtaskIds || subtaskIds.length === 0) {
          const stepDur = Math.max(5, Math.floor(parent.duration / 3));
          for (let i = 1; i <= 3; i++) {
            App.tasks.add({
              title: `${parent.title} — шаг ${i}`,
              category: parent.category,
              priority: parent.priority,
              duration: stepDur
            });
          }
          App.tasks.remove(parent.id);
        } else {
          await App.api.fetchTasks();
          App.render.renderAll();
        }
      }
    }
    this.close();
  },
  getRandomQuote() {
    const q = App.quotes[App.state.settings.lang];
    return q[Math.floor(Math.random() * q.length)];
  }
};

/* ─────────────── 10. VOICE ─────────────── */
App.voice = {
  mediaRecorder: null,
  audioChunks: [],
  _ensureOverlay() {
    if (document.getElementById('voice-overlay')) return;
    const ov = document.createElement('div');
    ov.id = 'voice-overlay';
    ov.className = 'modal-backdrop hidden';
    ov.innerHTML = `
      <div class="flex flex-col items-center">
        <div class="relative w-24 h-24 mb-8">
          <div class="absolute inset-0 rounded-full bg-brand-primary/20 animate-ping" style="animation-duration:2s"></div>
          <div class="absolute inset-3 rounded-full bg-brand-primary/30 animate-ping" style="animation-duration:2s;animation-delay:0.3s"></div>
          <button onclick="App.voice.finish()" class="absolute inset-0 m-auto w-16 h-16 rounded-full bg-brand-primary hover:bg-brand-primary-hover flex items-center justify-center transition-colors">
            <i data-lucide="mic" class="w-7 h-7 text-white"></i>
          </button>
        </div>
        <p class="text-zinc-200 text-lg font-medium mb-2" data-i18n="voice_listening">Говорите...</p>
        <p class="text-zinc-500 text-sm max-w-xs text-center" data-i18n="voice_hint">Напомни подготовить отчёт к завтрашнему утру</p>
        <button onclick="App.voice.cancel()" class="mt-10 p-2 text-zinc-600 hover:text-zinc-300 transition-colors">
          <i data-lucide="x" class="w-6 h-6"></i>
        </button>
      </div>`;
    document.body.appendChild(ov);
  },
  async open() {
    this._ensureOverlay();
    document.getElementById('voice-overlay').classList.remove('hidden');
    App.ui.applyLanguage();
    App._refreshIcons();

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
          ? 'audio/webm;codecs=opus'
          : (MediaRecorder.isTypeSupported('audio/mp4') ? 'audio/mp4' : '');
        this.mediaRecorder = mimeType ? new MediaRecorder(stream, { credentials: mimeType }) : new MediaRecorder(stream);
        this.audioChunks = [];
        this.mediaRecorder.ondataavailable = e => {
          if (e.data.size > 0) this.audioChunks.push(e.data);
        };
        this.mediaRecorder.onstop = () => {
          const audioBlob = new Blob(this.audioChunks, { type: mimeType || 'audio/webm' });
          this.uploadAudio(audioBlob);
          stream.getTracks().forEach(t => t.stop());
        };
        this.mediaRecorder.start();
      } catch (e) {
        console.warn('Microphone access not granted or unsupported:', e);
      }
    }
  },
  cancel() {
    const ov = document.getElementById('voice-overlay');
    if (ov) ov.classList.add('hidden');
    if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
      this.mediaRecorder.stop();
      this.audioChunks = [];
    }
  },
  finish() {
    const ov = document.getElementById('voice-overlay');
    if (ov) ov.classList.add('hidden');
    if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
      this.mediaRecorder.stop();
    } else {
      const lang = App.state.settings.lang;
      const text = lang === 'ru'
        ? 'Подготовить отчёт к завтрашнему утру'
        : 'Prepare the report by tomorrow morning';
      App.aiPipeline.run(text);
    }
  },
  async uploadAudio(blob) {
    const formData = new FormData();
    formData.append('file', blob, 'audio.webm');
    try {
      const response = await fetch('/api/v1/voice', {
        method: 'POST',
        body: formData,
        headers: App.api.token ? { 'Authorization': `Bearer ${App.api.token}` } : {}
      });
      if (response.ok) {
        const data = await response.json();
        if (data.text) {
          App.aiPipeline.run(data.text);
          return;
        }
      }
    } catch (e) {
      console.warn('Error uploading voice recording:', e);
    }
    // Fallback simulated phrase
    App.aiPipeline.run(App.state.settings.lang === 'ru' ? 'Подготовить отчёт к завтрашнему утру' : 'Prepare the report by tomorrow morning');
  }
};

/* ─────────────── 11. AI PIPELINE ─────────────── */
App.aiPipeline = {
  _interval: null,
  _ensureOverlay() {
    if (document.getElementById('ai-pipeline-overlay')) return;
    const ov = document.createElement('div');
    ov.id = 'ai-pipeline-overlay';
    ov.className = 'modal-backdrop hidden';
    ov.innerHTML = `
      <div class="modal-content max-w-sm mx-4 relative overflow-hidden">
        <div class="absolute top-0 left-0 w-full h-0.5 bg-brand-border">
          <div id="ai-progress" class="h-full bg-gradient-to-r from-brand-primary to-purple-500 transition-all duration-100" style="width:0%"></div>
        </div>
        <div class="flex justify-between items-center mb-4 pt-2">
          <div class="flex items-center gap-2">
            <i data-lucide="sparkles" class="w-5 h-5 text-brand-primary"></i>
            <h3 class="text-base font-semibold text-zinc-100">AI Assistant</h3>
          </div>
          <span id="ai-timer" class="text-sm font-mono text-zinc-500">5.0s</span>
        </div>
        <div class="bg-brand-base/50 rounded-lg p-3 border border-brand-border mb-4 ai-shimmer">
          <p id="ai-task-text" class="text-sm text-zinc-300 italic"></p>
        </div>
        <div class="space-y-3" id="ai-stages">
          <div class="flex items-center gap-3 text-zinc-500" id="stage-0">
            <i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i>
            <span class="text-sm" data-i18n="ai_analyzing">Анализ контекста...</span>
          </div>
          <div class="flex items-center gap-3 text-zinc-600 opacity-40" id="stage-1">
            <i data-lucide="search" class="w-4 h-4"></i>
            <span class="text-sm" data-i18n="ai_evaluating">Поиск лучшего окна...</span>
          </div>
          <div class="flex items-center gap-3 text-zinc-600 opacity-40" id="stage-2">
            <i data-lucide="bar-chart-2" class="w-4 h-4"></i>
            <span class="text-sm" data-i18n="ai_assigning">Определение приоритета...</span>
          </div>
          <div class="flex items-center gap-3 text-zinc-600 opacity-40" id="stage-3">
            <i data-lucide="layout" class="w-4 h-4"></i>
            <span class="text-sm" data-i18n="ai_generating">Создание карточки...</span>
          </div>
        </div>
      </div>`;
    document.body.appendChild(ov);
  },
  run(taskText) {
    this._ensureOverlay();
    document.getElementById('ai-task-text').textContent = '"' + taskText + '"';
    App.ui.applyLanguage();
    App._refreshIcons();

    const overlay = document.getElementById('ai-pipeline-overlay');
    overlay.classList.remove('hidden');

    const stageIcons = ['loader-2', 'search', 'bar-chart-2', 'layout'];
    for (let i = 0; i < 4; i++) {
      const st = document.getElementById(`stage-${i}`);
      if (!st) continue;
      st.className = i === 0
        ? 'flex items-center gap-3 text-brand-primary'
        : 'flex items-center gap-3 text-zinc-600 opacity-40';
      const icon = st.querySelector('i, svg');
      if (icon) {
        icon.setAttribute('data-lucide', stageIcons[i]);
        if (i === 0) icon.classList.add('animate-spin');
        else icon.classList.remove('animate-spin');
      }
    }
    App._refreshIcons();

    let time = 5.0;
    const total = 5.0;
    const timerEl = document.getElementById('ai-timer');
    const progressEl = document.getElementById('ai-progress');

    if (this._interval) clearInterval(this._interval);
    this._interval = setInterval(() => {
      time -= 0.1;
      if (time <= 0) {
        clearInterval(this._interval);
        this._interval = null;
        timerEl.textContent = '0.0s';
        progressEl.style.width = '100%';
        setTimeout(() => {
          overlay.classList.add('hidden');
          const catMap = {
            study: ['отчёт', 'отчет', 'лекци', 'задач', 'report', 'lecture', 'assignment', 'exam', 'homework', 'учеб'],
            sport: ['тренир', 'спорт', 'gym', 'workout', 'run', 'бег'],
            home: ['убор', 'готов', 'clean', 'cook', 'дом'],
            errand: ['купить', 'buy', 'shop', 'заказ', 'оплат'],
            health: ['врач', 'здоров', 'doctor', 'health', 'витамин'],
            work: ['работ', 'проект', 'work', 'project', 'deploy', 'код']
          };
          let detectedCat = 'work';
          const lower = taskText.toLowerCase();
          for (const [cat, keywords] of Object.entries(catMap)) {
            if (keywords.some(kw => lower.includes(kw))) { detectedCat = cat; break; }
          }
          App.tasks.add({ title: taskText, category: detectedCat, priority: 4, duration: 45 });
        }, 200);
        return;
      }

      timerEl.textContent = time.toFixed(1) + 's';
      progressEl.style.width = `${((total - time) / total) * 100}%`;

      const stageIdx = Math.min(3, Math.floor((total - time) / (total / 4)));
      for (let i = 0; i < 4; i++) {
        const st = document.getElementById(`stage-${i}`);
        if (!st) continue;
        const icon = st.querySelector('i, svg');
        if (i < stageIdx) {
          st.className = 'flex items-center gap-3 text-emerald-500';
          if (icon) { icon.setAttribute('data-lucide', 'check-circle'); icon.classList.remove('animate-spin'); }
        } else if (i === stageIdx) {
          st.className = 'flex items-center gap-3 text-brand-primary';
          if (icon) { icon.setAttribute('data-lucide', 'loader-2'); icon.classList.add('animate-spin'); }
        } else {
          st.className = 'flex items-center gap-3 text-zinc-600 opacity-40';
        }
      }
      App._refreshIcons();
    }, 100);
  }
};

/* ─────────────── 12. RENDER ENGINE ─────────────── */
App.render = {
  _categoryColors: {
    study: { bg: 'bg-purple-500/10', text: 'text-purple-400', border: 'border-purple-500/20' },
    sport: { bg: 'bg-orange-500/10', text: 'text-orange-400', border: 'border-orange-500/20' },
    home: { bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/20' },
    errand: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/20' },
    work: { bg: 'bg-blue-500/10', text: 'text-blue-400', border: 'border-blue-500/20' },
    health: { bg: 'bg-red-500/10', text: 'text-red-400', border: 'border-red-500/20' },
    other: { bg: 'bg-zinc-500/10', text: 'text-zinc-400', border: 'border-zinc-500/20' }
  },
  _priorityColors: {
    1: 'text-zinc-500', 2: 'text-zinc-500', 3: 'text-yellow-500', 4: 'text-orange-500', 5: 'text-red-500'
  },

  _renderTaskCard(task) {
    const cat = this._categoryColors[task.category] || this._categoryColors.other;
    const isDone = task.status === 'done';
    const catLabel = App.t('cat_' + task.category);

    return `
      <div class="glass-card p-3.5 flex gap-3 group animate-fade-in ${isDone ? 'opacity-50' : ''}">
        <button onclick="App.tasks.toggleStatus('${task.id}')"
          class="mt-0.5 w-5 h-5 rounded-full border-2 shrink-0 flex items-center justify-center transition-colors
          ${isDone ? 'border-emerald-500 bg-emerald-500/20' : 'border-zinc-600 hover:border-brand-primary'}">
          ${isDone ? '<i data-lucide="check" class="w-3 h-3 text-emerald-500"></i>' : ''}
        </button>
        <div class="flex-1 min-w-0 cursor-pointer" onclick="App.focusGuard.open('${task.id}')">
          <div class="flex items-center justify-between gap-2 mb-1">
            <h4 class="text-sm font-medium truncate ${isDone ? 'line-through text-zinc-500' : 'text-zinc-100'}">${task.title}</h4>
            ${task.fixedTime ? `<span class="text-xs font-mono text-brand-primary shrink-0">${task.fixedTime}</span>` : ''}
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="${cat.bg} ${cat.text} ${cat.border} border px-1.5 py-0.5 rounded text-[11px]">${catLabel}</span>
            <span class="text-zinc-500 flex items-center gap-1">
              <i data-lucide="clock" class="w-3 h-3"></i>${App.ui.formatTime(task.duration)}
            </span>
            <span class="${this._priorityColors[task.priority]} text-[11px] font-medium">P${task.priority}</span>
          </div>
        </div>
        <button onclick="event.stopPropagation();App.tasks.remove('${task.id}')"
          class="opacity-0 group-hover:opacity-100 transition-opacity self-center p-1 text-zinc-600 hover:text-red-400">
          <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
        </button>
      </div>`;
  },

  _renderKanbanCard(task) {
    const cat = this._categoryColors[task.category] || this._categoryColors.other;
    const catLabel = App.t('cat_' + task.category);

    return `
      <div class="kanban-card group" draggable="true"
        ondragstart="event.dataTransfer.setData('text/plain','${task.id}');this.classList.add('is-dragging')"
        ondragend="this.classList.remove('is-dragging')">
        <h4 class="text-sm font-medium text-zinc-200 mb-2">${task.title}</h4>
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2 text-xs">
            <span class="${cat.bg} ${cat.text} px-1.5 py-0.5 rounded text-[11px]">${catLabel}</span>
            <span class="text-zinc-600 font-mono">${App.ui.formatTime(task.duration)}</span>
          </div>
          <button onclick="App.tasks.remove('${task.id}')"
            class="opacity-0 group-hover:opacity-100 transition-opacity text-zinc-600 hover:text-red-400 p-0.5">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
          </button>
        </div>
      </div>`;
  },

  _renderTimelineSlot(slot) {
    const typeStyles = {
      block: 'border-zinc-800 bg-zinc-900/50 opacity-40',
      task: 'border-brand-border bg-brand-surface',
      free: 'border-dashed border-zinc-800 bg-transparent opacity-30'
    };
    const style = typeStyles[slot.type] || typeStyles.free;
    const dur = slot.endMin - slot.startMin;

    return `
      <div class="flex gap-3 items-stretch">
        <div class="flex flex-col items-center w-10 pt-1.5 shrink-0">
          <span class="text-[11px] font-mono text-zinc-600">${slot.startTime}</span>
          <div class="w-px flex-1 bg-brand-border mt-1"></div>
        </div>
        <div class="flex-1 rounded-lg p-2.5 border ${style} mb-1">
          <div class="flex items-center justify-between">
            <span class="text-xs font-medium ${slot.type === 'task' ? 'text-zinc-200' : 'text-zinc-500'}">${slot.label}</span>
            <span class="text-[10px] font-mono text-zinc-600">${dur}m</span>
          </div>
        </div>
      </div>`;
  },

  renderTimeline() {
    const slots = App.timeline.generate();
    const containers = [
      document.getElementById('timeline-container'),
      document.getElementById('desktop-timeline-container')
    ].filter(Boolean);

    const html = slots.length > 0
      ? slots.map(s => this._renderTimelineSlot(s)).join('')
      : '<div class="text-center text-zinc-600 text-sm py-6">No schedule</div>';

    containers.forEach(c => { c.innerHTML = html; });
  },

  renderTasks() {
    const todayTasks = App.tasks.getToday();
    const containers = [
      document.getElementById('today-tasks-container'),
      document.getElementById('desktop-tasks-container')
    ].filter(Boolean);

    const activeTasks = todayTasks.filter(t => t.status !== 'done');
    const doneTasks = todayTasks.filter(t => t.status === 'done');
    const sorted = [...activeTasks.sort((a, b) => b.priority - a.priority), ...doneTasks];

    const html = sorted.length > 0
      ? sorted.map(t => this._renderTaskCard(t)).join('')
      : `<div class="text-center text-zinc-600 text-sm py-8 border border-dashed border-brand-border rounded-xl">${App.t('empty_today')}</div>`;

    containers.forEach(c => { c.innerHTML = html; });

    // Update stats
    const total = todayTasks.filter(t => t.status !== 'done').length;
    const progress = todayTasks.filter(t => t.status === 'progress').length;
    const done = todayTasks.filter(t => t.status === 'done').length;
    const todo = todayTasks.filter(t => t.status === 'todo').length;

    ['stat-total', 'dstat-total'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = total; });
    ['stat-progress', 'dstat-progress'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = progress; });
    ['stat-done', 'dstat-done'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = done; });
    ['dstat-todo'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = todo; });
  },

  renderKanban() {
    const colPairs = [
      { status: 'todo', ids: ['kanban-col-todo', 'dkanban-col-todo'] },
      { status: 'progress', ids: ['kanban-col-progress', 'dkanban-col-progress'] },
      { status: 'done', ids: ['kanban-col-done', 'dkanban-col-done'] }
    ];

    const allTasks = App.tasks.getAll();

    colPairs.forEach(({ status, ids }) => {
      const tasks = allTasks.filter(t => t.status === status);
      const html = tasks.length > 0
        ? tasks.map(t => this._renderKanbanCard(t)).join('')
        : `<div class="text-center text-zinc-600 text-xs py-4">${App.t('kanban_empty')}</div>`;

      ids.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = html;
      });
    });

    document.querySelectorAll('[data-status-count]').forEach(el => {
      const s = el.dataset.statusCount;
      el.textContent = allTasks.filter(t => t.status === s).length;
    });
  },

  renderStreak() {
    document.querySelectorAll('.streak-count').forEach(el => {
      el.textContent = App.state.streak.count;
    });
  },

  renderSettings() {
    const s = App.state.settings;
    ['setting-lang', 'dsetting-lang'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = s.lang;
    });
    ['setting-energy', 'dsetting-energy'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = s.energyProfile;
    });
    ['setting-focus-freq', 'dsetting-focus-freq'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = s.focusFrequency;
    });
  },

  renderEnergyChart() {
    const container = document.getElementById('energy-chart');
    if (!container) return;

    const isLark = App.state.settings.energyProfile === 'lark';
    const larkData = [30, 70, 95, 100, 85, 60, 40, 55, 70, 50, 30, 20, 15, 10, 5, 5, 5, 5];
    const owlData  = [5, 10, 15, 20, 30, 40, 50, 60, 75, 85, 95, 100, 90, 80, 65, 50, 35, 20];
    const data = isLark ? larkData : owlData;

    container.innerHTML = data.map((v) => {
      const opacity = v > 70 ? '1' : v > 40 ? '0.6' : '0.3';
      return `<div class="flex-1 rounded-sm bg-brand-primary transition-all duration-300" style="height:${v}%;opacity:${opacity}"></div>`;
    }).join('');
  },

  renderAll() {
    this.renderTimeline();
    this.renderTasks();
    this.renderKanban();
    this.renderStreak();
    this.renderSettings();
    this.renderEnergyChart();
    App.ui.applyLanguage();
    App._refreshIcons();
  }
};

/* ─────────────── 13. UI UTILITIES ─────────────── */
App.ui = {
  formatTime(minutes) {
    const hr = Math.floor(minutes / 60);
    const min = minutes % 60;
    if (hr > 0 && min > 0) return `${hr}${App.t('time_hr')} ${min}${App.t('time_min')}`;
    if (hr > 0) return `${hr}${App.t('time_hr')}`;
    return `${min}${App.t('time_min')}`;
  },

  switchTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
    const mTab = document.getElementById(`tab-${tabId}`);
    if (mTab) mTab.classList.remove('hidden');

    document.querySelectorAll('.tab-content-desktop').forEach(el => el.classList.add('hidden'));
    const dTab = document.getElementById(`dtab-${tabId}`);
    if (dTab) dTab.classList.remove('hidden');

    document.querySelectorAll('.nav-btn').forEach(btn => {
      if (btn.dataset.tab === tabId) {
        btn.classList.add('text-zinc-100', 'bg-brand-elevated');
        btn.classList.remove('text-zinc-500');
      } else {
        btn.classList.remove('text-zinc-100', 'bg-brand-elevated');
        btn.classList.add('text-zinc-500');
      }
    });

    if (tabId === 'kanban') {
      setTimeout(() => App.kanban.initDragAndDrop(), 50);
    }

    App.render.renderAll();
  },

  showToast(iconName, text, duration = 3000) {
    const toast = document.createElement('div');
    toast.className = 'fixed bottom-6 left-1/2 -translate-x-1/2 bg-brand-surface border border-brand-border text-zinc-200 px-4 py-2.5 rounded-lg shadow-lg flex items-center gap-2.5 z-[200] animate-slide-up';
    toast.innerHTML = `<i data-lucide="${iconName}" class="w-4 h-4 text-brand-primary"></i><span class="text-sm">${text}</span>`;
    document.body.appendChild(toast);
    App._refreshIcons(toast);
    setTimeout(() => {
      toast.style.transition = 'opacity 0.2s ease';
      toast.style.opacity = '0';
      setTimeout(() => toast.remove(), 200);
    }, duration);
  },

  applyLanguage() {
    const lang = App.state.settings.lang;
    const dict = App.i18n[lang];
    if (!dict) return;

    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
      const key = el.getAttribute('data-i18n-placeholder');
      if (dict[key]) el.placeholder = dict[key];
    });
  },

  copyToClipboard(customText) {
    const text = customText || App.state.calendarUrl || 'webcal://tasks.whsyxo.dev/api/v1/calendar/feed.ics';
    navigator.clipboard.writeText(text).then(() => {
      App.ui.showToast('check', App.t('toast_copied'));
    }).catch(() => {
      const ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      App.ui.showToast('check', App.t('toast_copied'));
    });
  },

  openTaskModal(editId) {
    let modal = document.getElementById('task-modal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'task-modal';
      modal.className = 'modal-backdrop hidden';
      modal.innerHTML = `
        <div class="modal-content max-w-md mx-4">
          <div class="flex items-center justify-between mb-5">
            <h3 id="tm-heading" class="text-base font-semibold text-zinc-100" data-i18n="modal_add_title">Новая задача</h3>
            <button onclick="document.getElementById('task-modal').classList.add('hidden')" class="p-1 text-zinc-500 hover:text-zinc-300 transition-colors">
              <i data-lucide="x" class="w-5 h-5"></i>
            </button>
          </div>
          <div class="space-y-3">
            <div>
              <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_title">Название</label>
              <input type="text" id="tm-title" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-200 outline-none focus:border-brand-primary transition-colors placeholder-zinc-600">
            </div>
            <div>
              <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_description">Описание</label>
              <textarea id="tm-desc" rows="2" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-200 outline-none focus:border-brand-primary transition-colors placeholder-zinc-600 resize-none"></textarea>
            </div>
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_category">Категория</label>
                <select id="tm-category" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-300 outline-none focus:border-brand-primary cursor-pointer">
                  <option value="study">Учёба</option>
                  <option value="work">Работа</option>
                  <option value="sport">Спорт</option>
                  <option value="home">Дом</option>
                  <option value="errand">Дела</option>
                  <option value="health">Здоровье</option>
                  <option value="other">Другое</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_priority">Приоритет</label>
                <select id="tm-priority" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-300 outline-none focus:border-brand-primary cursor-pointer">
                  <option value="1">P1 — Low</option>
                  <option value="2">P2</option>
                  <option value="3" selected>P3 — Mid</option>
                  <option value="4">P4</option>
                  <option value="5">P5 — High</option>
                </select>
              </div>
            </div>
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_duration">Длительность (мин)</label>
                <input type="number" id="tm-duration" value="30" min="5" step="5" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-300 outline-none focus:border-brand-primary">
              </div>
              <div>
                <label class="block text-xs font-medium text-zinc-500 mb-1" data-i18n="lbl_fixed_time">Фиксированное время</label>
                <input type="time" id="tm-fixed" class="w-full bg-brand-base border border-brand-border rounded-lg px-3 py-2 text-sm text-zinc-300 outline-none focus:border-brand-primary">
              </div>
            </div>
            <input type="hidden" id="tm-edit-id" value="">
            <button onclick="App.ui.saveTaskFromModal()" class="w-full py-2.5 rounded-lg bg-brand-primary hover:bg-brand-primary-hover text-white text-sm font-medium transition-colors mt-2" data-i18n="btn_save">Сохранить</button>
          </div>
        </div>`;
      document.body.appendChild(modal);
    }

    document.getElementById('tm-title').value = '';
    document.getElementById('tm-desc').value = '';
    document.getElementById('tm-category').value = 'study';
    document.getElementById('tm-priority').value = '3';
    document.getElementById('tm-duration').value = '30';
    document.getElementById('tm-fixed').value = '';
    document.getElementById('tm-edit-id').value = editId || '';

    if (editId) {
      const task = App.state.tasks.find(t => t.id === editId);
      if (task) {
        document.getElementById('tm-title').value = task.title;
        document.getElementById('tm-desc').value = task.description || '';
        document.getElementById('tm-category').value = task.category;
        document.getElementById('tm-priority').value = task.priority;
        document.getElementById('tm-duration').value = task.duration;
        document.getElementById('tm-fixed').value = task.fixedTime || '';
      }
    }

    App.ui.applyLanguage();
    App._refreshIcons(modal);
    modal.classList.remove('hidden');
    setTimeout(() => document.getElementById('tm-title').focus(), 100);
  },

  saveTaskFromModal() {
    const title = document.getElementById('tm-title').value.trim();
    if (!title) return;

    const data = {
      title,
      description: document.getElementById('tm-desc').value.trim(),
      category: document.getElementById('tm-category').value,
      priority: parseInt(document.getElementById('tm-priority').value, 10),
      duration: parseInt(document.getElementById('tm-duration').value, 10) || 30,
      fixedTime: document.getElementById('tm-fixed').value || null
    };

    const editId = document.getElementById('tm-edit-id').value;
    if (editId) {
      App.tasks.update(editId, data);
    } else {
      App.tasks.add(data);
    }

    document.getElementById('task-modal').classList.add('hidden');
  },

  updateClock() {
    const el = document.getElementById('status-bar-clock');
    if (el) {
      const now = new Date();
      el.textContent = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
    }
  }
};

/* ─────────────── HELPERS ─────────────── */
App.t = (key) => {
  const dict = App.i18n[App.state.settings.lang];
  return (dict && dict[key]) || key;
};

App._refreshIcons = (root) => {
  if (typeof lucide !== 'undefined') {
    try { lucide.createIcons(root ? { root } : undefined); } catch (e) { /* ignore */ }
  }
};

/* ─────────────── 14. INIT ─────────────── */
App.init = async () => {
  App.persist.load();

  // TMA Check & Expand
  if (window.Telegram?.WebApp) {
    window.Telegram.WebApp.expand();
    window.Telegram.WebApp.ready();
  }

  // Attempt backend auth & sync
  try {
    await App.api.auth();
    await App.api.fetchTasks();
  } catch (e) {
    console.log('Backend sync skipped or offline:', e);
  }

  // Seed sample defaults if empty
  if (App.state.tasks.length === 0) {
    App.state.tasks = [
      { id: 't1', title: 'Математика №231 (типовой расчёт)', description: '', category: 'study', priority: 3, deadline: null, duration: 45, fixedTime: '09:30', status: 'todo', createdAt: new Date().toISOString(), completedAt: null, isRecurring: false, recurringPattern: null },
      { id: 't2', title: 'Купить протеин и витамины D3', description: '', category: 'errand', priority: 2, deadline: null, duration: 20, fixedTime: null, status: 'todo', createdAt: new Date().toISOString(), completedAt: null, isRecurring: false, recurringPattern: null },
      { id: 't3', title: 'Тренировка: грудь и трицепс', description: '', category: 'sport', priority: 5, deadline: null, duration: 90, fixedTime: '17:00', status: 'todo', createdAt: new Date().toISOString(), completedAt: null, isRecurring: false, recurringPattern: null },
      { id: 't4', title: 'Повторить лекцию по базам данных', description: '', category: 'study', priority: 3, deadline: null, duration: 60, fixedTime: null, status: 'todo', createdAt: new Date().toISOString(), completedAt: null, isRecurring: false, recurringPattern: null },
      { id: 't5', title: 'Оплатить интернет и ЖКХ', description: '', category: 'home', priority: 1, deadline: null, duration: 10, fixedTime: null, status: 'todo', createdAt: new Date().toISOString(), completedAt: null, isRecurring: false, recurringPattern: null },
      { id: 't6', title: 'Утренняя зарядка', description: '', category: 'sport', priority: 2, deadline: null, duration: 15, fixedTime: null, status: 'done', createdAt: new Date().toISOString(), completedAt: new Date().toISOString(), isRecurring: false, recurringPattern: null }
    ];
    App.state.constraints = [
      { id: 'c1', name: 'Сон', startTime: '00:00', endTime: '08:00', type: 'sleep' },
      { id: 'c2', name: 'Утренняя рутина', startTime: '08:00', endTime: '09:00', type: 'block' }
    ];
    App.persist.save();
  }

  // Event delegation for nav buttons
  document.addEventListener('click', e => {
    const navBtn = e.target.closest('.nav-btn');
    if (navBtn && navBtn.dataset.tab) {
      App.ui.switchTab(navBtn.dataset.tab);
    }
  });

  // Settings change handlers (both mobile and desktop)
  ['setting-lang', 'dsetting-lang'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', e => {
      App.state.settings.lang = e.target.value;
      App.persist.save();
      App.render.renderAll();
    });
  });

  ['setting-energy', 'dsetting-energy'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', e => {
      App.state.settings.energyProfile = e.target.value;
      App.persist.save();
      App.render.renderEnergyChart();
    });
  });

  ['setting-focus-freq', 'dsetting-focus-freq'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', e => {
      App.state.settings.focusFrequency = parseInt(e.target.value, 10);
      App.persist.save();
    });
  });

  // Kanban DnD init
  App.kanban.initDragAndDrop();

  // Initial render
  App.render.renderAll();

  // Clock
  App.ui.updateClock();
  setInterval(App.ui.updateClock, 30000);

  // Expose globals for inline onclick handlers
  window.openTaskModal = App.ui.openTaskModal.bind(App.ui);
  window.openVoice = App.voice.open.bind(App.voice);
};

// Boot
document.addEventListener('DOMContentLoaded', App.init);
