import json
from datetime import datetime

FILE = "tasks.json"

PRIORITIES = {"1": "High", "2": "Medium", "3": "Low"}


def load_tasks():
    try:
        with open(FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_tasks(tasks):
    with open(FILE, "w") as file:
        json.dump(tasks, file, indent=4)


def get_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        print("Please enter a valid number.")
        return None


def add_task(task_name):
    tasks = load_tasks()

    due_date = input("Enter due date (YYYY-MM-DD) or press Enter to skip: ").strip()
    if due_date:
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Saving without due date.")
            due_date = ""

    print("Priority: 1. High  2. Medium  3. Low")
    priority_choice = input("Choose priority (default: Medium): ").strip()
    priority = PRIORITIES.get(priority_choice, "Medium")

    task = {
        "task": task_name,
        "completed": False,
        "due_date": due_date,
        "priority": priority,
    }

    tasks.append(task)
    save_tasks(tasks)
    print("Task added successfully!")


def _format_task(i, task, today):
    status = "✔ Done  " if task["completed"] else "❌ Pending"
    due = task.get("due_date") or "No due date"
    priority = task.get("priority", "Medium")
    overdue_text = ""

    if due != "No due date":
        try:
            due_date = datetime.strptime(due, "%Y-%m-%d").date()
            if not task["completed"] and due_date < today:
                overdue_text = " ⚠ OVERDUE"
        except ValueError:
            overdue_text = " ⚠ INVALID DATE"

    return f"{i:>2}. [{priority:<6}] {task['task']:<30} | {status} | Due: {due}{overdue_text}"


def view_tasks(filter_mode="all"):
    tasks = load_tasks()

    if not tasks:
        print("No tasks found.")
        return

    today = datetime.now().date()
    completed = sum(1 for t in tasks if t["completed"])
    print(f"\n===== TASK LIST ===== ({completed}/{len(tasks)} completed)")

    if filter_mode == "pending":
        display = [(i + 1, t) for i, t in enumerate(tasks) if not t["completed"]]
    elif filter_mode == "done":
        display = [(i + 1, t) for i, t in enumerate(tasks) if t["completed"]]
    else:
        display = [(i + 1, t) for i, t in enumerate(tasks)]

    if not display:
        print("No tasks match the filter.")
        return

    for i, task in display:
        print(_format_task(i, task, today))


def delete_task(index):
    tasks = load_tasks()
    if index < 1 or index > len(tasks):
        print("Error: Task not found!")
        return
    removed = tasks.pop(index - 1)
    save_tasks(tasks)
    print(f"Deleted: {removed['task']}")


def toggle_task(index):
    tasks = load_tasks()
    if index < 1 or index > len(tasks):
        print("Error: Task not found!")
        return
    task = tasks[index - 1]
    task["completed"] = not task["completed"]
    save_tasks(tasks)
    state = "completed" if task["completed"] else "marked as pending"
    print(f"Task '{task['task']}' {state}.")


def search_tasks(keyword):
    tasks = load_tasks()
    keyword = keyword.lower()
    today = datetime.now().date()

    matches = [(i + 1, t) for i, t in enumerate(tasks) if keyword in t["task"].lower()]

    if not matches:
        print(f"No tasks found matching '{keyword}'.")
        return

    print(f"\n===== SEARCH RESULTS for '{keyword}' ===== ({len(matches)} found)")
    for i, task in matches:
        print(_format_task(i, task, today))


def edit_task(index):
    tasks = load_tasks()
    if index < 1 or index > len(tasks):
        print("Error: Task not found!")
        return

    task = tasks[index - 1]
    print(f"Editing: {task['task']}")

    new_name = input(f"New name (Enter to keep '{task['task']}'): ").strip()
    if new_name:
        task["task"] = new_name

    current_due = task.get("due_date") or "none"
    new_due = input(f"New due date (Enter to keep '{current_due}'): ").strip()
    if new_due:
        try:
            datetime.strptime(new_due, "%Y-%m-%d")
            task["due_date"] = new_due
        except ValueError:
            print("Invalid date format, keeping existing.")

    print("Priority: 1. High  2. Medium  3. Low")
    current_priority = task.get("priority", "Medium")
    p = input(f"New priority (Enter to keep '{current_priority}'): ").strip()
    if p in PRIORITIES:
        task["priority"] = PRIORITIES[p]

    save_tasks(tasks)
    print("Task updated!")


while True:
    print("\n===== TO-DO LIST MENU =====")
    print("1. Add Task")
    print("2. View All Tasks")
    print("3. View Pending Tasks")
    print("4. View Completed Tasks")
    print("5. Toggle Complete / Pending")
    print("6. Edit Task")
    print("7. Delete Task")
    print("8. Search Tasks")
    print("0. Exit")

    choice = input("Enter choice: ").strip()

    if choice == "1":
        task_name = input("Enter task name: ").strip()
        if task_name:
            add_task(task_name)
        else:
            print("Task name cannot be empty.")

    elif choice == "2":
        view_tasks("all")

    elif choice == "3":
        view_tasks("pending")

    elif choice == "4":
        view_tasks("done")

    elif choice == "5":
        view_tasks()
        index = get_int("Enter task number to toggle: ")
        if index is not None:
            toggle_task(index)

    elif choice == "6":
        view_tasks()
        index = get_int("Enter task number to edit: ")
        if index is not None:
            edit_task(index)

    elif choice == "7":
        view_tasks()
        index = get_int("Enter task number to delete: ")
        if index is not None:
            confirm = input(f"Delete task #{index}? (y/n): ").strip().lower()
            if confirm == "y":
                delete_task(index)
            else:
                print("Cancelled.")

    elif choice == "8":
        keyword = input("Enter search keyword: ").strip()
        if keyword:
            search_tasks(keyword)
        else:
            print("Keyword cannot be empty.")

    elif choice == "0":
        print("Goodbye!")
        break

    else:
        print("Invalid choice. Please enter a number from the menu.")
