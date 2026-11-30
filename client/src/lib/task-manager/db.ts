import { openDB, type DBSchema } from 'idb';

interface Task {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: 'low' | 'medium' | 'high' | 'urgent';
  status: 'not-started' | 'in-progress' | 'completed' | 'overdue';
  dueDate: string;
  completed: boolean;
  createdAt: number;
  updatedAt: number;
  recurrence?: {
    frequency: 'daily' | 'weekly' | 'monthly';
    interval: number;
  };
}

interface Category {
  id: string;
  name: string;
  color: string;
}

interface TaskDB extends DBSchema {
  tasks: {
    key: string;
    value: Task;
    indexes: { 'dueDate': string, 'status': string };
  };
  categories: {
    key: string;
    value: Category;
  };
}

const DB_NAME = 'TaskManagerDB';
const DB_VERSION = 1;

export const dbPromise = openDB<TaskDB>(DB_NAME, DB_VERSION, {
  upgrade(db) {
    db.createObjectStore('tasks', { keyPath: 'id' }).createIndex('dueDate', 'dueDate');
    db.createObjectStore('categories', { keyPath: 'id' });
  },
});
