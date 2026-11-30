export const exportData = async () => {
  const { tasks, categories } = await taskService.getAllTasks()
  const data = {
    version: '1.0.0',
    exportedAt: new Date().toISOString(),
    tasks,
    categories,
  }
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `task-manager-backup-${new Date().toISOString().split('T')[0]}.json`
  a.click()
  URL.revokeObjectURL(url)
}

export const importData = async (file: File) => {
  const text = await file.text()
  const data = JSON.parse(text)

  if (data.version !== '1.0.0') {
    throw new Error('Invalid backup format')
  }

  // Clear existing data
  await taskService.deleteAllTasks()
  await taskService.clearCategories()

  // Import categories first
  if (data.categories && data.categories.length > 0) {
    for (const cat of data.categories) {
      await taskService.addCategory({ name: cat.name, color: cat.color || '#88B09A' })
    }
  }

  // Import tasks
  if (data.tasks && data.tasks.length > 0) {
    for (const task of data.tasks) {
      await taskService.addTask({
        ...task,
        id: task.id || crypto.randomUUID(),
        createdAt: task.createdAt || Date.now(),
        updatedAt: task.updatedAt || Date.now(),
      })
    }
  }

  await taskService.refresh()
}

export const backupTasks = async () => {
  const tasks = await taskService.getAllTasks()
  const categories = await taskService.getCategories()
  const data = JSON.stringify({ tasks, categories }, null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `task-manager-export-${new Date().toISOString().split('T')[0]}.json`
  a.click()
  URL.revokeObjectURL(url)
}
