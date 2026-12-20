import json

import pytest

import task_manager as tm


@pytest.fixture(autouse=True)
def tmp_tasks_file(tmp_path, monkeypatch):
    path = tmp_path / "tasks.json"
    monkeypatch.setattr(tm, "TASKS_FILE", str(path))
    return path


def test_load_missing_file_returns_empty():
    assert tm.load_tasks() == []


def test_add_persists(tmp_tasks_file):
    tasks = []
    tm.add_task(tasks, "buy milk")
    assert json.loads(tmp_tasks_file.read_text()) == [{"description": "buy milk", "completed": False}]
    assert tm.load_tasks() == tasks


def test_mark_completed_and_delete():
    tasks = []
    tm.add_task(tasks, "a")
    tm.add_task(tasks, "b")
    tm.mark_completed(tasks, 1)
    assert tasks[0]["completed"] is True
    tm.delete_task(tasks, 2)
    assert tm.load_tasks() == [{"description": "a", "completed": True}]


@pytest.mark.parametrize("idx", [0, 3, -1])
def test_invalid_index_does_not_change(idx, capsys):
    tasks = [{"description": "a", "completed": False}]
    tm.mark_completed(tasks, idx)
    tm.delete_task(tasks, idx)
    assert tasks == [{"description": "a", "completed": False}]
    assert "Invalid task index" in capsys.readouterr().out


def test_corrupted_file_does_not_crash(tmp_tasks_file):
    tmp_tasks_file.write_text("{not json")
    with pytest.raises(tm.TaskStorageError):
        tm.load_tasks()
    assert tm.main() == 1
    assert tmp_tasks_file.read_text() == "{not json"


def test_main_non_numeric_index_does_not_crash(monkeypatch, capsys):
    inputs = iter(["3", "abc", "4", "x", "5"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    tm.main()
    assert "valid number" in capsys.readouterr().out


def test_main_rejects_empty_description(monkeypatch):
    inputs = iter(["1", "   ", "5"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    tm.main()
    assert tm.load_tasks() == []


@pytest.mark.parametrize(
    "invalid",
    ['{"description": "a"}', '["a"]', '[{"description": "a", "completed": 1}]',
     '[{"description": " ", "completed": false}]'],
)
def test_invalid_schema_blocks_replacement(tmp_tasks_file, invalid):
    tmp_tasks_file.write_text(invalid, encoding="utf-8")
    tasks = []
    with pytest.raises(tm.TaskStorageError):
        tm.add_task(tasks, "nova")
    assert tmp_tasks_file.read_text(encoding="utf-8") == invalid
    assert tasks == []


def test_atomic_failure_preserves_saved_and_in_memory_tasks(tmp_tasks_file, monkeypatch):
    tasks = [{"description": "a", "completed": False}]
    tm.save_tasks(tasks)

    def fail_replace(*_):
        raise OSError("simulated replace failure")

    monkeypatch.setattr(tm.os, "replace", fail_replace)
    with pytest.raises(tm.TaskStorageError):
        tm.mark_completed(tasks, 1)
    assert tm.load_tasks() == tasks == [{"description": "a", "completed": False}]
    assert list(tmp_tasks_file.parent.iterdir()) == [tmp_tasks_file]


def test_unicode_round_trip(tmp_tasks_file):
    tasks = []
    tm.add_task(tasks, "  Revisão técnica  ")
    assert tm.load_tasks() == [{"description": "Revisão técnica", "completed": False}]
    assert "Revisão" in tmp_tasks_file.read_text(encoding="utf-8")
