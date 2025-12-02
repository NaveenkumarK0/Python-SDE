# todo.py
import sys
from task_manager import add_task, list_tasks, mark_done, delete_task, update_task


def handle():
    if len(sys.argv) < 2:
        print("Usage: python todo.py [command] [arguments]")
        return

    command = sys.argv[1]

    # ADD --------------------------------------
    if command == "add":
        if len(sys.argv) < 3:
            print('Usage: python todo.py add "Task description"')
            return

        description = sys.argv[2]
        priority = "medium"
        due = None

        if "--priority" in sys.argv:
            i = sys.argv.index("--priority")
            if i + 1 < len(sys.argv):
                priority = sys.argv[i + 1]

        if "--due" in sys.argv:
            i = sys.argv.index("--due")
            if i + 1 < len(sys.argv):
                due = sys.argv[i + 1]

        add_task(description, priority, due)

    # LIST -------------------------------------
    elif command == "list":
        list_tasks()

    # DONE -------------------------------------
    elif command == "done":
        if len(sys.argv) < 3:
            print("Usage: python todo.py done <id>")
            return
        mark_done(int(sys.argv[2]))

    # DELETE -----------------------------------
    elif command == "delete":
        if len(sys.argv) < 3:
            print("Usage: python todo.py delete <id>")
            return
        delete_task(int(sys.argv[2]))

    # UPDATE -----------------------------------
    elif command == "update":
        if len(sys.argv) < 4:
            print('Usage: python todo.py update <id> "new description"')
            return

        task_id = int(sys.argv[2])
        new_description = sys.argv[3]

        priority = None
        due = None

        if "--priority" in sys.argv:
            i = sys.argv.index("--priority")
            priority = sys.argv[i + 1]

        if "--due" in sys.argv:
            i = sys.argv.index("--due")
            due = sys.argv[i + 1]

        update_task(task_id, new_description, priority, due)

    else:
        print("Unknown command:", command)


if __name__ == "__main__":
    handle()
