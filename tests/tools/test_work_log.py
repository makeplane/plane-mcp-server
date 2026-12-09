"""Work log dispatch tests."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize("logged_at", ["", "2026-12-04"], ids=["omitted", "with-date"])
def test_work_log_create_passes_logged_at(registered, spy, logged_at):
    arguments: dict[str, object] = {
        "action": "create",
        "project_id": "project-1",
        "workitem_id": "issue-1",
        "duration": 90,
        "description": "Backend fix",
    }
    expected: dict[str, object] = {"duration": 90, "description": "Backend fix"}
    if logged_at:
        arguments["logged_at"] = logged_at
        expected["logged_at"] = logged_at

    registered["work_log"].fn(**arguments)

    call = spy.recorder.only()
    assert call.method == "work_items.work_logs.create"
    assert call.kwargs["workspace_slug"] == "acme"
    assert call.kwargs["project_id"] == "project-1"
    assert call.kwargs["work_item_id"] == "issue-1"
    assert call.kwargs["data"] == expected


@pytest.mark.parametrize(
    ("extra_args", "expected"),
    [
        ({"duration": 60}, {"duration": 60}),
        ({"duration": 60, "logged_at": "2026-12-03"}, {"duration": 60, "logged_at": "2026-12-03"}),
        ({"logged_at": "2026-12-03"}, {"logged_at": "2026-12-03"}),
    ],
    ids=["omitted", "with-duration-and-date", "date-only"],
)
def test_work_log_update_passes_logged_at(registered, spy, extra_args, expected):
    registered["work_log"].fn(
        action="update",
        project_id="project-1",
        workitem_id="issue-1",
        work_log_id="log-1",
        **extra_args,
    )

    call = spy.recorder.only()
    assert call.method == "work_items.work_logs.update"
    assert call.kwargs["workspace_slug"] == "acme"
    assert call.kwargs["project_id"] == "project-1"
    assert call.kwargs["work_item_id"] == "issue-1"
    assert call.kwargs["work_log_id"] == "log-1"
    assert call.kwargs["data"] == expected