import { useTasks } from '@/hooks/use-tasks';
import { Plus, Trash2, Square, Edit, Folder, FolderOpen, CheckCircle } from 'lucide-react';
import { useState } from 'react';

export default function CategoriesPage() {
  const { tasks, categories } = useTasks();
  const [newCategory, setNewCategory] = useState('');
  const [editing, setEditing] = useState<string | null>(null);
  const [editName, setEditName] = useState('');

  const handleCreate = async () => {
    if (!newCategory.trim()) return;
    await taskService.addCategory({ name: newCategory, color: getRandomColor() });
    setNewCategory('');
    await taskService.refresh();
  };

  const handleDelete = async (id: string) => {
    await taskService.deleteCategory(id);
    await taskService.refresh();
  };

  const handleEdit = async (id: string, name: string) => {
    setEditing(id);
    setEditName(name);
  };

  const handleSave = async (id: string, name: string) => {
    if (!name.trim()) return;
    // We need to update - since IndexedDB schema has fixed keyPath, we'll delete and re-add
    await handleDelete(id);
    await handleCreateCategory(name.trim());
    setEditing(null);
  };

  const handleCreateCategory = async (name: string) => {
    await taskService.addCategory({ name, color: getRandomColor() });
    await taskService.refresh();
  };

  return (
    <div className="space-y-6">
      <div className="border-b pb-4">
        <h1 className="text-2xl font-serif font-bold text-foreground">Task Categories</h1>
        <p className="text-sm text-muted-foreground">Organize tasks with color-coded categories.</p>
      </div>

      {/* Create Category Form */}
      <div className="rounded-xl border bg-card p-4 shadow-xs mb-6">
        <div className="flex gap-3">
          <input
            type="text"
            placeholder="New category name..."
            value={newCategory}
            onChange={(e) => setNewCategory(e.target.value)}
            className="flex-1 rounded-lg border bg-secondary px-3 py-2 text-sm"
          />
          <button
            onClick={handleCreate}
            className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
          >
            <Plus className="size-4" /> Create
          </button>
        </div>
      </div>

      {/* Categories List */}
      <div className="rounded-xl border bg-card p-6 shadow-xs">
        <h2 className="text-lg font-serif font-semibold mb-4">Your Categories</h2>
        <div className="grid grid-cols-2 gap-3">
          {categories.map((cat: any) => (
            <div key={cat.id} className="rounded-lg border bg-secondary p-4 flex items-center gap-3">
              <div className={`w-8 h-8 rounded-md bg-${cat.color} flex items-center justify-center font-medium text-xs text-primary-foreground`}>
                {cat.name.charAt(0)}
              </div>
              <span className="font-medium">{cat.name}</span>
              <div className="flex gap-2">
                <button
                  onClick={() => handleEdit(cat.id, cat.name)}
                  className="text-xs text-amber-600 hover:underline"
                >
                  <Edit className="size-3" />
                </button>
                <button
                  onClick={() => handleDelete(cat.id)}
                  className="text-xs text-red-600 hover:underline"
                >
                  <Trash2 className="size-3" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Edit Modal */}
      {editing && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="rounded-xl border bg-card p-6 shadow-xl max-w-md w-full">
            <h3 className="text-lg font-serif font-semibold mb-4">Rename Category</h3>
            <input
              type="text"
              value={editName}
              onChange={(e) => setEditName(e.target.value)}
              className="rounded-lg border bg-secondary px-3 py-2 text-sm w-full"
            />
            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setEditing(null)}
                className="flex-1 rounded-lg bg-secondary px-4 py-2 text-sm"
              >
                Cancel
              </button>
              <button
                onClick={() => handleSave(editing, editName)}
                className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// Helper function for random colors
function getRandomColor(): string {
  const colors = ['#88B09A', '#D0A8A8', '#C0B5B8', '#E5D4C0', '#A0B2C6', '#F5E9D7', '#D5B28F'];
  return colors[Math.floor(Math.random() * colors.length)];
}
