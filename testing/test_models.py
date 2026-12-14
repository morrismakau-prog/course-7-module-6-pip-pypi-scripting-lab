import pytest

from lib.models import Task, User


def test_add_task_assigns_incrementing_ids():
    user = User("alice")
    assert user.add_task("one").task_id == 1
    assert user.add_task("two").task_id == 2


def test_empty_title_rejected():
    with pytest.raises(ValueError):
        User("alice").add_task("   ")


def test_complete_task_marks_done():
    user = User("alice")
    task = user.add_task("write report")
    user.complete_task(task.task_id)
    assert task.completed is True


def test_complete_twice_raises():
    user = User("alice")
    task = user.add_task("x")
    user.complete_task(task.task_id)
    with pytest.raises(ValueError):
        user.complete_task(task.task_id)


def test_unknown_task_raises():
    with pytest.raises(LookupError):
        User("alice").complete_task(99)


def test_round_trip_dict():
    user = User("alice")
    user.add_task("x")
    clone = User.from_dict(user.to_dict())
    assert clone.tasks[0].title == "x"
    assert isinstance(clone.tasks[0], Task)
