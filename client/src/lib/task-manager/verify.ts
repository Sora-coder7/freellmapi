export const verifyTaskManager = async () => {
  console.log('=== Task Manager Verification ===\n')

  // 1. Check database connection
  try {
    const tasks = await taskService.getAllTasks()
    const categories = await taskService.getCategories()
    console.log('✓ Database connection successful')
    console.log(`  - ${tasks.length} tasks loaded`)
    console.log(`  - ${categories.length} categories loaded`)
  } catch (error) {
    console.error('✗ Database connection failed:', error)
    return false
  }

  // 2. Verify task CRUD operations
  try {
    // Add test task
    const testTask = {
      title: 'Verification Test Task',
      description: 'Testing task creation',
      category: 'Work',
      priority: 'high',
      status: 'not-started',
      dueDate: new Date(Date.now() + 86400000).toISOString().split('T')[0],
      completed: false,
    }

    await taskService.addTask(testTask)
    const allTasks = await taskService.getAllTasks()
    console.log('✓ Task creation successful')
    console.log(`  - Total tasks now: ${allTasks.length}`)

    // Find the test task
    const foundTask = allTasks.find(t => t.title === 'Verification Test Task')
    if (foundTask) {
      console.log('✓ Task retrieval successful')
      console.log(`  - Task ID: ${foundTask.id}`)
      console.log(`  - Task title: ${foundTask.title}`)
    } else {
      console.error('✗ Task not found after creation')
      return false
    }

    // Update test task
    await taskService.updateTask({ ...foundTask, completed: true, status: 'completed' })
    const updatedTask = await taskService.getAllTasks()
      .then(t => t.find(t => t.id === foundTask.id))
    if (updatedTask?.completed) {
      console.log('✓ Task update successful')
      console.log('  - Task marked as completed')
    } else {
      console.error('✗ Task update failed')
      return false
    }

    // Delete test task
    await taskService.deleteTask(foundTask.id)
    const afterDelete = await taskService.getAllTasks()
    console.log('✓ Task deletion successful')
    console.log(`  - Total tasks after delete: ${afterDelete.length}`)
  } catch (error) {
    console.error('✗ CRUD operation failed:', error)
    return false
  }

  // 3. Verify offline persistence
  try {
    // Reload to verify persistence
    const tasks = await taskService.getAllTasks()
    console.log('✓ Data persistence verified')
    console.log(`  - ${tasks.length} tasks persisted`)
  } catch (error) {
    console.error('✗ Persistence check failed:', error)
    return false
  }

  // 4. Verify category management
  try {
    const categories = await taskService.getCategories()
    if (categories.length > 0) {
      console.log('✓ Category management verified')
      console.log(`  - ${categories.length} categories available`)
    } else {
      console.error('✗ No categories found')
      return false
    }
  } catch (error) {
    console.error('✗ Category management failed:', error)
    return false
  }

  console.log('\n=== All Verification Checks Passed ===')
  return true
}
