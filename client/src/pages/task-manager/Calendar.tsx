import { useTasks } from '@/hooks/use-tasks';
import { Calendar as CalendarIcon, CheckCircle2, Circle } from 'lucide-react';

export default function CalendarPage() {
  const { tasks } = useTasks();
  const today = new Date().toISOString().split('T')[0];

  return (
    <div className="space-y-6">
      <div className="border-b pb-4">
        <h1 className="text-2xl font-serif font-bold text-foreground">Calendar & Planner</h1>
        <p className="text-sm text-muted-foreground">Interactive spreadsheet calendar view of your task completions.</p>
      </div>

      <div className="rounded-xl border bg-card p-6 shadow-xs">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-serif font-semibold">Today's Schedule ({today})</h2>
          <CalendarIcon className="size-5 text-muted-foreground" />
        </div>

        <div className="space-y-3">
          {tasks.map(task => (
            <div key={task.id} className="flex items-center justify-between border-b pb-3">
              <div className="flex items-center gap-3">
                {task.completed ? <CheckCircle2 className="size-4 text-emerald-600" /> : <Circle className="size-4 text-muted-foreground" />}
                <span className={`text-sm font-medium ${task.completed ? 'line-through text-muted-foreground' : ''}`}>{task.title}</span>
              </div>
              <span className="text-xs text-muted-foreground">{task.category}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
