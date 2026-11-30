import { useTasks } from '@/hooks/use-tasks';
import { LineChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend, CartesianGrid } from 'recharts';
import { CheckCircle2, Circle, Calendar as CalendarIcon } from 'lucide-react';
import { useState } from 'react';

export default function AnalyticsPage() {
  const { tasks } = useTasks();
  const [selectedPeriod, setSelectedPeriod] = useState<'week' | 'month' | 'year'>('month');
  const today = new Date();

  // Calculate period data based on selection
  const periodData = selectedPeriod === 'week'
    ? calculateWeeklyData(today)
    : selectedPeriod === 'year'
      ? calculateYearlyData(today)
      : calculateMonthlyData(today);

  function calculateWeeklyData(today: Date) {
    const days = [];
    for (let i = 6; i >= 0; i--) {
      const date = new Date(today);
      date.setDate(today.getDate() - i);
      const dayStr = date.toISOString().split('T')[0];
      const dayTasks = tasks.filter(t => {
        const taskDate = new Date(t.createdAt).toISOString().split('T')[0];
        return taskDate === dayStr;
      });
      const completed = dayTasks.filter(t => t.completed).length;
      days.push({
        date: date.toLocaleDateString('en-US', { weekday: 'short' }),
        completed,
        total: dayTasks.length,
      });
    }
    return { type: 'week', data: days };
  }

  function calculateMonthlyData(today: Date) {
    const daysInMonth = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate();
    const days = [];
    for (let i = daysInMonth - 1; i >= 0; i--) {
      const date = new Date(today.getFullYear(), today.getMonth(), i + 1);
      const dayStr = date.toISOString().split('T')[0];
      const dayTasks = tasks.filter(t => {
        const taskDate = new Date(t.createdAt).toISOString().split('T')[0];
        return taskDate === dayStr;
      });
      const completed = dayTasks.filter(t => t.completed).length;
      days.push({
        date: date.toLocaleDateString('en-US', { month: 'numeric' }),
        completed,
        total: dayTasks.length,
      });
    }
    return { type: 'month', data: days };
  }

  function calculateYearlyData(today: Date) {
    const months = [];
    for (let i = 11; i >= 0; i--) {
      const month = (today.getMonth() - i + 12) % 12;
      const year = i === 0 ? today.getFullYear() : i < 0 && today.getMonth() - i < 0 ? today.getFullYear() - 1 : today.getFullYear();
      const startDate = new Date(year, month, 1).toISOString().split('T')[0];
      const endDate = new Date(year, month + 1 === 12 ? year + 1 : year, 0).toISOString().split('T')[0];
      const monthTasks = tasks.filter(t => {
        const taskDate = new Date(t.createdAt).toISOString().split('T')[0];
        return taskDate >= startDate && taskDate <= endDate;
      });
      const completed = monthTasks.filter(t => t.completed).length;
      months.push({
        month: new Date(year, month).toLocaleString('en-US', { month: 'short' }),
        completed,
        total: monthTasks.length,
      });
    }
    return { type: 'year', data: months };
  }

  const totalCompleted = tasks.filter(t => t.completed).length;
  const totalTasks = tasks.length;

  return (
    <div className="space-y-6">
      <div className="border-b pb-4">
        <h1 className="text-2xl font-serif font-bold text-foreground">Analytics</h1>
        <p className="text-sm text-muted-foreground">Track your productivity trends and performance over time.</p>
      </div>

      {/* Period Selector */}
      <div className="rounded-xl border bg-card p-4 shadow-xs mb-6">
        <h3 className="text-sm font-semibold mb-3">Select Period</h3>
        <div className="flex gap-2">
          ['week', 'month', 'year'].map((period) => (
            <button
              key={period}
              onClick={() => setSelectedPeriod(period as 'week' | 'month' | 'year')}
              className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${
                selectedPeriod === period ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground hover:bg-muted'
              }`}
            >
              {period}
            </button>
          ))
        </div>
      </div>

      {/* Progress Chart */}
      <div className="rounded-xl border bg-card p-6 shadow-xs">
        <h2 className="text-lg font-serif font-semibold mb-4">Progress Over Time</h2>
        <ResponsiveContainer width="100%" height={300}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" stroke={true} tick={{ fontSize: 10, rotate: 45 }} />
          <YAxis domain={[0, 100]} domainLabel={{ text: 'Completion %', fontSize: 12 }} />
          <Tooltip />
          <Legend verticalAlign="bottom" height={36} />
          <Area
            type="monotone"
            dataKey="completionPct"
            stroke="#88B09A"
            fill="rgba(136, 176, 154, 0.15)"
            activeDot={{ r: 8 }}
          />
          <YAxis domain={[0, 100]} domainLabel={{ text: 'Percentage', fontSize: 12 }} />
        </ResponsiveContainer>
      </div>

      {/* Period-specific stats */}
      {periodData.type === 'week' && (
        <div className="grid grid-cols-7 gap-2 text-center mt-6">
          {periodData.data.map((d) => (
            <div key={d.date} className="rounded-xl border bg-muted p-2">
              <span className="font-medium">{d.date}</span>
              <div className="text-xs">
                {d.total > 0 ? `${Math.round((d.completed / d.total) * 100)}%` : '0%'}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Summary Metrics */}
      <div className="grid grid-cols-2 gap-4 mt-6">
        <div className="rounded-xl border bg-card p-6">
          <div className="text-2xl font-serif font-bold text-emerald-600">{totalCompleted}</div>
          <div className="text-sm text-muted-foreground font-medium">Completed</div>
        </div>
        <div className="rounded-xl border bg-card p-6">
          <div className="text-2xl font-serif font-bold text-amber-600">{totalTasks}</div>
          <div className="text-sm text-muted-foreground font-medium">Total Tasks</div>
        </div>
        <div className="rounded-xl border bg-card p-6">
          <div className="text-2xl font-serif font-bold text-amber-600">{Math.round((totalCompleted / totalTasks) * 100)}%</div>
          <div className="text-sm text-muted-foreground font-medium">Completion Rate</div>
        </div>
        <div className="rounded-xl border bg-card p-6">
          <div className="text-2xl font-serif font-bold text-purple-600">7 days</div>
          <div className="text-sm text-muted-foreground font-medium">Avg Productivity</div>
        </div>
      </div>
    </div>
  );
}
