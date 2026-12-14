"""Command-line interface: argparse commands wired to the OOP models."""
from __future__ import annotations

import argparse
import sys

try:
    import colorama                  # third-party package installed with pip
    from colorama import Fore, Style
except ImportError:                  # still works (without colours) if it is missing
    colorama = None

    class Fore:
        GREEN = CYAN = RED = ""

    class Style:
        RESET_ALL = ""

from lib.models import User
from lib.storage import TaskStore


# ---- terminal feedback -----------------------------------------------------
def success(msg: str) -> None:
    print(f"{Fore.GREEN}[OK] {msg}{Style.RESET_ALL}")


def info(msg: str) -> None:
    print(f"{Fore.CYAN}{msg}{Style.RESET_ALL}")


def error(msg: str) -> None:
    print(f"{Fore.RED}[ERROR] {msg}{Style.RESET_ALL}", file=sys.stderr)


# ---- command handlers ------------------------------------------------------
def add_task(args: argparse.Namespace, store: TaskStore) -> None:
    users = store.load()
    user = users.setdefault(args.user, User(args.user))
    task = user.add_task(args.title)
    store.save(users)
    success(f"Added task {task.task_id} for {user.name}: {task.title}")


def complete_task(args: argparse.Namespace, store: TaskStore) -> None:
    users = store.load()
    if args.user not in users:
        raise LookupError(f"User '{args.user}' not found.")
    task = users[args.user].complete_task(args.task_id)
    store.save(users)
    success(f"Completed task {task.task_id} for {args.user}: {task.title}")


def list_tasks(args: argparse.Namespace, store: TaskStore) -> None:
    users = store.load()
    if args.user not in users:
        raise LookupError(f"User '{args.user}' not found.")
    tasks = users[args.user].tasks
    if not tasks:
        info(f"{args.user} has no tasks yet.")
        return
    info(f"Tasks for {args.user}:")
    for task in tasks:
        print(f"  {task}")


# ---- parser ----------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task_cli.py",
        description="Manage tasks for user accounts from the command line.",
    )
    parser.add_argument("--data-file", default="tasks.json",
                        help="where tasks are stored (default: tasks.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add-task", help="add a task to a user's account")
    p_add.add_argument("user", help="account name")
    p_add.add_argument("title", help="task description (quote it if it has spaces)")
    p_add.set_defaults(func=add_task)

    p_done = sub.add_parser("complete-task", help="mark a task as complete")
    p_done.add_argument("user", help="account name")
    p_done.add_argument("task_id", type=int, help="id shown by add-task / list-tasks")
    p_done.set_defaults(func=complete_task)

    p_list = sub.add_parser("list-tasks", help="show all of a user's tasks")
    p_list.add_argument("user", help="account name")
    p_list.set_defaults(func=list_tasks)

    return parser


def main(argv: list[str] | None = None) -> int:
    if colorama is not None:
        colorama.just_fix_windows_console()
    args = build_parser().parse_args(argv)
    store = TaskStore(args.data_file)
    try:
        args.func(args, store)
    except (ValueError, LookupError) as exc:
        error(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
