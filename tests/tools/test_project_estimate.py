"""Validation for the project estimate tool's JSON points parameter."""

import pytest


@pytest.mark.parametrize(
    ("points", "message"),
    [
        ('["1"]', "Error: points[0] must be an object."),
        ('[{"value": "1"}, {"key": 1}]', "Error: points[1].value: Field required."),
    ],
)
def test_create_points_rejects_invalid_entries_before_calling_plane(points, message, registered, spy):
    result = registered["project_estimate"].fn(
        action="create_points", project_id="project-1", estimate_id="estimate-1", points=points
    )

    assert result == message
    assert not spy.recorder.calls


def test_create_points_keeps_valid_points_and_zero_sort_key(registered, spy):
    registered["project_estimate"].fn(
        action="create_points",
        project_id="project-1",
        estimate_id="estimate-1",
        points='[{"value": "1", "key": 0}, {"value": "2", "key": 1}]',
    )

    assert [(point.value, point.key) for point in spy.recorder.only().kwargs["data"]] == [("1", 0), ("2", 1)]
