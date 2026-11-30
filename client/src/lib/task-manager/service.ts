import { dbPromise } from './db';

export const taskService = {
  async getAllTasks() {
    return (await dbPromise).getAll('tasks');
  },
  async addTask(task: any) {
    return (await dbPromise).add('tasks', { ...task, id: crypto.randomUUID(), createdAt: Date.now(), updatedAt: Date.now() });
  },
  async updateTask(task: any) {
    return (await dbPromise).put('tasks', { ...task, updatedAt: Date.now() });
  },
  async deleteTask(id: string) {
    return (await dbPromise).delete('tasks', id);
  },
  async deleteAllTasks() {
    const db = await dbPromise;
    const tx = db.transaction('tasks', 'readwrite');
    await tx.store.clear();
    await tx.done;
  },
  async getCategories() {
    return (await dbPromise).getAll('categories');
  },
  async addCategory(category: any) {
    return (await dbPromise).add('categories', { ...category, id: crypto.randomUUID() });
  },
  async deleteCategory(id: string) {
    return (await dbPromise).delete('categories', id);
  },
  async clearCategories() {
    const db = await dbPromise;
    const tx = db.transaction('categories', 'readwrite');
    await tx.store.clear();
    await tx.done;
  },
  async refresh() {
    // Trigger any reactive updates if needed
    return true;
  }
};
