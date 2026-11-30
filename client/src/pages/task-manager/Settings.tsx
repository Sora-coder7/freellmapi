import { useTasks } from '@/hooks/use-tasks';
import { Plus, Trash2, Settings, CheckCircle2, Circle, RefreshCw } from 'lucide-react';
import { useState } from 'react';

export default function SettingsPage() {
  const { tasks, categories } = useTasks();
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [theme, setTheme] = useState<'light' | 'dark' | 'system'>('system');

  const defaultCategories = [
    { name: 'Personal', color: '#88B09A' },
    { name: 'Work', color: '#D0A8A8' },
    { name: 'Study', color: '#C0B5B8' },
    { name: 'Health', color: '#E5D4C0' },
    { name: 'Finance', color: '#A0B2C6' },
  ];

  return (
    <div className="space-y-6">
      <div className="border-b pb-4">
        <h1 className="text-2xl font-serif font-bold text-foreground">Settings</h1>
        <p className="text-sm text-muted-foreground">Configure your Task Manager preferences.</p>
      </div>

      {/* Theme Settings */}
      <div className="rounded-xl border bg-card p-6 shadow-xs mb-6">
        <h2 className="text-lg font-serif font-semibold mb-4">Appearance</h2>
        <div className="flex gap-2">
          ['light', 'dark', 'system'].map((t) => (
            <button
              key={t}
              onClick={() => setTheme(t as 'light' | 'dark' | 'system')}
              className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${
                theme === t ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground hover:bg-muted'
              }`}
            >
              {t}
            </button>
          ))
        </div>
      </div>

      {/* Quick Add Task from Settings */}
      <div className="rounded-xl border bg-card p-6 shadow-xs mb-6">
        <h2 className="text-lg font-serif font-semibold mb-4">Add Quick Task</h2>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!newTaskTitle.trim()) return;
            // Add task logic would go here
            setNewTaskTitle('');
          }}
        >
          <input
            type="text"
            placeholder="Task title..."
            value={newTaskTitle}
            onChange={(e) => setNewTaskTitle(e.target.value)}
            className="flex-1 rounded-lg border bg-secondary px-3 py-2 text-sm"
          />
          <button type="submit" className="inline-flex items-center justify-center gap-1 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground">
            <Plus className="size-4" /> Add
          </button>
        </form>
      </div>

      {/* Category Management */}
      <div className="rounded-xl border bg-card p-6 shadow-xs mb-6">
        <h2 className="text-lg font-serif font-semibold mb-4">Manage Categories</h2>
        <p className="text-sm text-muted-foreground mb-3">Default categories:</p>
        <div className="grid grid-cols-2 gap-3">
          {defaultCategories.map((cat) => (
            <div key={cat.name} className="rounded-lg border bg-secondary p-3 flex items-center gap-2">
              <div className={`w-6 h-6 rounded-md bg-${cat.color} flex items-center justify-center font-medium text-xs`}>
                {cat.name.charAt(0)}
              </div>
              <span className="font-medium text-sm">{cat.name}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Statistics Summary */}
      <div className="rounded-xl border bg-card p-6 shadow-xs">
        <h2 className="text-lg font-serif font-semibold mb-4">Productivity Summary</h2>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <div className="text-2xl font-serif font-bold text-emerald-600">{tasks.length}</div>
            <div className="text-xs text-muted-foreground">Total Tasks</div>
          </div>
          <div>
            <div className="text-2xl font-serif font-bold text-amber-600">{tasks.filter(t => t.completed).length}</div>
            <div className="text-xs text-muted-foreground">Completed</div>
          </div>
        </div>
      </div>
    </div>
  );
}
