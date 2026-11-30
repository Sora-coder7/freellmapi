import { useState, useEffect } from 'react';
import { taskService } from '@/lib/task-manager/service';

export function useTasks() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    const loadedTasks = await taskService.getAllTasks();
    const loadedCategories = await taskService.getCategories();

    // Seed defaults if empty
    if (loadedCategories.length === 0) {
      const defaultCategories = [
        { name: 'Personal', color: '#88B09A' },
        { name: 'Work', color: '#D0A8A8' },
        { name: 'Study', color: '#C0B5B8' },
        { name: 'Health', color: '#E5D4C0' },
        { name: 'Finance', color: '#A0B2C6' },
      ];
      for (const cat of defaultCategories) {
        await taskService.addCategory(cat);
      }
    }

    if (loadedTasks.length === 0) {
      const sampleTasks = [
        { title: 'Morning Review & Planning', description: 'Review daily targets', category: 'Personal', priority: 'high', status: 'completed', dueDate: new Date().toISOString().split('T')[0], completed: true },
        { title: 'Complete Q3 Project Proposal', description: 'Finish slides and numbers', category: 'Work', priority: 'urgent', status: 'in-progress', dueDate: new Date().toISOString().split('T')[0], completed: false },
        { title: 'Workout Session', description: 'Cardio and core training', category: 'Health', priority: 'medium', status: 'not-started', dueDate: new Date().toISOString().split('T')[0], completed: false },
      ];
      for (const t of sampleTasks) {
        await taskService.addTask(t);
      }
    }

    setTasks(await taskService.getAllTasks());
    setCategories(await taskService.getCategories());
    setLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const addTask = async (task: any) => {
    await taskService.addTask(task);
    await loadData();
  };

  const updateTask = async (task: any) => {
    await taskService.updateTask(task);
    await loadData();
  };

  const deleteTask = async (id: string) => {
    await taskService.deleteTask(id);
    await loadData();
  };

  return { tasks, categories, loading, addTask, updateTask, deleteTask, refresh: loadData };
}
