from datetime import UTC, datetime, timedelta

import pytest

from todo import add, overdue

NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)


def test_add_keeps_the_title():
    tasks = []
    add(tasks, "  Renew the domain ")
    assert tasks[0]["title"] == "Renew the domain"


def test_a_task_needs_a_title():
    with pytest.raises(ValueError):
        add([], "   ")


def test_overdue_finds_late_tasks():
    tasks = []
    add(tasks, "Pay the invoice", due=NOW - timedelta(days=1))
    add(tasks, "Back up the database", due=NOW + timedelta(days=1))
    add(tasks, "Read the docs")
    assert [t["title"] for t in overdue(tasks, NOW)] == ["Pay the invoice"]
