import json

import pytest

from lib.cli import main


@pytest.fixture
def run(tmp_path):
    data_file = tmp_path / "tasks.json"

    def _run(*argv):
        return main(["--data-file", str(data_file), *argv])

    _run.data_file = data_file
    return _run


def test_add_task_prints_feedback_and_persists(run, capsys):
    assert run("add-task", "alice", "Write report") == 0
    assert "Added task 1 for alice: Write report" in capsys.readouterr().out
    saved = json.loads(run.data_file.read_text())
    assert saved["alice"]["tasks"][0]["title"] == "Write report"


def test_complete_task_flow(run, capsys):
    run("add-task", "alice", "Write report")
    assert run("complete-task", "alice", "1") == 0
    assert "Completed task 1" in capsys.readouterr().out
    assert json.loads(run.data_file.read_text())["alice"]["tasks"][0]["completed"] is True


def test_complete_unknown_user_fails(run, capsys):
    assert run("complete-task", "ghost", "1") == 1
    assert "not found" in capsys.readouterr().err


def test_complete_unknown_task_fails(run, capsys):
    run("add-task", "alice", "x")
    assert run("complete-task", "alice", "42") == 1
    assert "no task with id 42" in capsys.readouterr().err


def test_complete_twice_fails(run, capsys):
    run("add-task", "alice", "x")
    run("complete-task", "alice", "1")
    capsys.readouterr()
    assert run("complete-task", "alice", "1") == 1
    assert "already complete" in capsys.readouterr().err


def test_list_tasks_shows_status(run, capsys):
    run("add-task", "alice", "one")
    run("add-task", "alice", "two")
    run("complete-task", "alice", "1")
    capsys.readouterr()
    assert run("list-tasks", "alice") == 0
    out = capsys.readouterr().out
    assert "[x] 1. one" in out
    assert "[ ] 2. two" in out


def test_missing_command_exits(run):
    with pytest.raises(SystemExit):
        run()


def test_non_integer_id_exits(run):
    with pytest.raises(SystemExit):
        run("complete-task", "alice", "abc")
