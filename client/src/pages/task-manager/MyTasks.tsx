import { useTasks } from '@/hooks/use-tasks';
import { useState } from 'react';
import { Plus, CheckCircle2, Circle, Calendar as CalendarIcon, Tag, Flame } from 'lucide-react';

export default function MyTasksPage() {
  const { tasks, categories, addTask, updateTask, deleteTask } = useTasks();
  const [filter, setFilter] = useState('all');
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState(categories[0]?.name || 'Personal');
  const [priority, setPriority] = useState<'low' | 'medium' | 'high' | 'urgent'>('medium');

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await addTask({
      title,
      description: '',
      category,
      priority,
      status: 'not-started',
      dueDate: new Date().toISOString().split('T')[0],
      completed: false,
    });
    setTitle('');
  };

  const filteredTasks = tasks.filter(t => {
    if (filter === 'completed') return t.completed;
    if (filter === 'active') return !t.completed;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b pb-4">
        <div>
          <h1 className="text-2xl font-serif font-bold text-foreground">My Tasks</h1>
          <p className="text-sm text-muted-foreground">Manage and organize all your personal tasks.</p>
        </div>
        <div className="flex gap-2">
          {['all', 'active', 'completed'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize transition-colors ${
                filter === f ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground hover:bg-muted'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <form onSubmit={handleCreate} className="grid grid-cols-1 sm:grid-cols-4 gap-3 rounded-xl border bg-card p-4 shadow-xs">
        <input
          type="text"
          placeholder="Task title..."
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="rounded-lg border bg-background px-3 py-2 text-sm sm:col-span-2"
        />
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border bg-background px-3 py-2 text-sm"
        >
          {categories.map((c: any) => (
            <option key={c.id} value={c.name}>{c.name}</option>
          ))}
        </select>
        <button type="submit" className="inline-flex items-center justify-center gap-1 rounded-lg bg-primary px-4 py-2 text-sm text-primary-foreground font-medium">
          <Plus className="size-4" /> Add Task
        </button>
      </form>

      <div className="space-y-3">
        {filteredTasks.map((task) => (
          <div key={task.id} className="flex items-center justify-between rounded-xl border bg-card p-4 shadow-xs">
            <div className="flex items-center gap-3">
              <button
                onClick={() => updateTask({ ...task, completed: !task.completed, status: !task.completed ? 'completed' : 'not-started' })}
                className="text-muted-foreground hover:text-foreground"
              >
                {task.completed ? <CheckCircle2 className="size-5 text-emerald-600" /> : <Circle className="size-5" />}
              </button>
              <div>
                <h3 className={`font-medium ${task.completed ? 'line-through text-muted-foreground' : ''}`}>{task.title}</h3>
                <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1"><Tag className="size-3" /> {task.category}</span>
                  <span>•</span>
                  <span>Due {task.dueDate}</span>
                </div>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <span className={`rounded-md px-2 py-1 text-xs font-medium uppercase ${
                task.priority === 'urgent' ? 'bg-red-100 text-red-700' :
                task.priority === 'high' ? 'bg-amber-100 text-amber-700' : 'bg-blue-100 text-blue-700'
              }`}>
                {task.priority}
              </span>
              <button onClick={() => deleteTask(task.id)} className="text-xs text-red-500 hover:underline">Delete</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
