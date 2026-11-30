import { useTasks } from '@/hooks/use-tasks';
import { CheckCircle2, Circle, Plus, TrendingUp, Calendar as CalendarIcon, BarChart3, Tag } from 'lucide-react';
import { useState } from 'react';

export default function TaskManagerDashboard() {
  const { tasks, categories, loading, addTask, updateTask, deleteTask } = useTasks();
  const [newTaskTitle, setNewTaskTitle] = useState('');

  if (loading) return <div className="p-8 text-center">Loading Task Manager...</div>;

  const completedCount = tasks.filter(t => t.completed).length;
  const totalCount = tasks.length;
  const percentage = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  const handleQuickAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTaskTitle.trim()) return;
    await addTask({
      title: newTaskTitle,
      description: '',
      category: categories[0]?.name || 'Personal',
      priority: 'medium',
      status: 'not-started',
      dueDate: new Date().toISOString().split('T')[0],
      completed: false,
    });
    setNewTaskTitle('');
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b pb-4">
        <div>
          <h1 className="text-2xl font-serif font-bold text-foreground">Task Manager Dashboard</h1>
          <p className="text-sm text-muted-foreground">Your premium spreadsheet-inspired productivity hub.</p>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border bg-card p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground font-medium">Today's Progress</span>
            <TrendingUp className="size-4 text-emerald-600" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-3xl font-serif font-bold">{percentage}%</span>
            <span className="text-xs text-muted-foreground">{completedCount} of {totalCount} completed</span>
          </div>
        </div>
        <div className="rounded-xl border bg-card p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground font-medium">Total Tasks</span>
            <CalendarIcon className="size-4 text-blue-600" />
          </div>
          <div className="mt-2 text-3xl font-serif font-bold">{totalCount}</div>
        </div>
        <div className="rounded-xl border bg-card p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground font-medium">Productivity Streak</span>
            <BarChart3 className="size-4 text-amber-600" />
          </div>
          <div className="mt-2 text-3xl font-serif font-bold">4 days</div>
        </div>
        <div className="rounded-xl border bg-card p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-sm text-muted-foreground font-medium">Active Categories</span>
            <Tag className="size-4 text-purple-600" />
          </div>
          <div className="mt-2 text-3xl font-serif font-bold">{categories.length}</div>
        </div>
      </div>

      {/* Quick Add & Spreadsheet Table */}
      <div className="rounded-xl border bg-card p-6 shadow-xs">
        <h2 className="text-lg font-serif font-semibold mb-4">Spreadsheet Task Tracker</h2>
        <form onSubmit={handleQuickAdd} className="flex gap-2 mb-6">
          <input
            type="text"
            placeholder="Add a new task..."
            value={newTaskTitle}
            onChange={(e) => setNewTaskTitle(e.target.value)}
            className="flex-1 rounded-lg border bg-background px-3 py-2 text-sm"
          />
          <button type="submit" className="inline-flex items-center gap-1 rounded-lg bg-primary px-4 py-2 text-sm text-primary-foreground font-medium">
            <Plus className="size-4" /> Add Task
          </button>
        </form>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm border-collapse">
            <thead>
              <tr className="border-b bg-muted/50 text-muted-foreground">
                <th className="p-3">Status</th>
                <th className="p-3">Task Name</th>
                <th className="p-3">Category</th>
                <th className="p-3">Priority</th>
                <th className="p-3">Deadline</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((task) => (
                <tr key={task.id} className="border-b hover:bg-muted/30 transition-colors">
                  <td className="p-3">
                    <button
                      onClick={() => updateTask({ ...task, completed: !task.completed, status: !task.completed ? 'completed' : 'not-started' })}
                      className="text-muted-foreground hover:text-foreground"
                    >
                      {task.completed ? <CheckCircle2 className="size-5 text-emerald-600" /> : <Circle className="size-5" />}
                    </button>
                  </td>
                  <td className={`p-3 font-medium ${task.completed ? 'line-through text-muted-foreground' : ''}`}>{task.title}</td>
                  <td className="p-3"><span className="rounded-md bg-secondary px-2 py-1 text-xs font-medium">{task.category}</span></td>
                  <td className="p-3">
                    <span className={`rounded-md px-2 py-1 text-xs font-medium uppercase ${
                      task.priority === 'urgent' ? 'bg-red-100 text-red-700' :
                      task.priority === 'high' ? 'bg-amber-100 text-amber-700' : 'bg-blue-100 text-blue-700'
                    }`}>
                      {task.priority}
                    </span>
                  </td>
                  <td className="p-3 text-muted-foreground">{task.dueDate}</td>
                  <td className="p-3 text-right">
                    <button onClick={() => deleteTask(task.id)} className="text-red-500 hover:underline text-xs font-medium">Delete</button>
                  </td>
                </tr>
              ))}
              {tasks.length === 0 && (
                <tr>
                  <td colSpan={6} className="p-6 text-center text-muted-foreground">No tasks found. Add one above!</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
