import json
import os
import sys
import tempfile
from pathlib import Path

TASKS_FILE = 'tasks.json'


class TaskStorageError(Exception):
    """Task data cannot be read or safely written."""


def _valid_tasks(data):
    return isinstance(data, list) and all(
        isinstance(task, dict)
        and isinstance(task.get('description'), str)
        and bool(task['description'].strip())
        and type(task.get('completed')) is bool
        for task in data
    )


def load_tasks():
    """Return tasks, treating only a missing file as a new list."""
    path = Path(TASKS_FILE)
    try:
        with path.open(encoding='utf-8') as file:
            tasks = json.load(file)
    except FileNotFoundError:
        return []
    except (ValueError, RecursionError, OSError) as exc:
        raise TaskStorageError(f"Cannot read {path}; the original file was not changed.") from exc

    if not _valid_tasks(tasks):
        raise TaskStorageError(f"Invalid task data in {path}; the original file was not changed.")
    return tasks


def save_tasks(tasks):
    """Validate before writing and replace only after a full temporary write."""
    if not _valid_tasks(tasks):
        raise TaskStorageError("Cannot save invalid task data.")
    load_tasks()  # Never replace an unreadable or malformed original.
    path = Path(TASKS_FILE)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', encoding='utf-8', dir=path.parent, prefix=f'.{path.name}.',
            suffix='.tmp', delete=False,
        ) as file:
            tmp = Path(file.name)
            json.dump(tasks, file, ensure_ascii=False, indent=4)
            file.write('\n')
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp, path)
    except (OSError, ValueError, RecursionError, TypeError) as exc:
        raise TaskStorageError(f"Cannot save {path}; the original file was not changed.") from exc
    finally:
        if tmp is not None:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass


def add_task(tasks, description):
    """Add a task only after successful persistence."""
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Task description cannot be empty.")
    updated = [*tasks, {'description': description.strip(), 'completed': False}]
    save_tasks(updated)
    tasks[:] = updated
    print(f"Task added: {updated[-1]['description']}")


def view_tasks(tasks):
    """View all tasks."""
    if not tasks:
        print("No tasks found.")
        return

    for index, task in enumerate(tasks, start=1):
        status = "Done" if task['completed'] else "Not Done"
        print(f"{index}. {task['description']} - {status}")


def mark_completed(tasks, task_index):
    """Mark a task as completed."""
    if not 1 <= task_index <= len(tasks):
        print("Invalid task index.")
        return
    updated = tasks.copy()
    updated[task_index - 1] = {**tasks[task_index - 1], 'completed': True}
    save_tasks(updated)
    tasks[:] = updated
    print(f"Task marked as completed: {tasks[task_index - 1]['description']}")


def delete_task(tasks, task_index):
    """Delete a task."""
    if not 1 <= task_index <= len(tasks):
        print("Invalid task index.")
        return
    updated = tasks.copy()
    deleted_task = updated.pop(task_index - 1)
    save_tasks(updated)
    tasks[:] = updated
    print(f"Task deleted: {deleted_task['description']}")


def read_index(prompt):
    """Read a task number; return None (with a message) if it is not an integer."""
    raw = input(prompt)
    try:
        return int(raw)
    except ValueError:
        print("Please enter a valid number.")
        return None

def main():
    try:
        tasks = load_tasks()
    except TaskStorageError as exc:
        print(exc, file=sys.stderr)
        return 1

    while True:
        print("\nTask Manager")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Mark Task as Completed")
        print("4. Delete Task")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            description = input("Enter task description: ").strip()
            if not description:
                print("Task description cannot be empty.")
            else:
                try:
                    add_task(tasks, description)
                except TaskStorageError as exc:
                    print(exc, file=sys.stderr)
        elif choice == '2':
            view_tasks(tasks)
        elif choice == '3':
            task_index = read_index("Enter the task number to mark as completed: ")
            if task_index is not None:
                try:
                    mark_completed(tasks, task_index)
                except TaskStorageError as exc:
                    print(exc, file=sys.stderr)
        elif choice == '4':
            task_index = read_index("Enter the task number to delete: ")
            if task_index is not None:
                try:
                    delete_task(tasks, task_index)
                except TaskStorageError as exc:
                    print(exc, file=sys.stderr)
        elif choice == '5':
            print("Exiting...")
            return 0
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    raise SystemExit(main())
