"""Link updates distinguish an omitted title from an explicit empty title."""

import pytest


@pytest.mark.parametrize(
    ("fields", "expected_payload"),
    [
        ({"title": ""}, {"title": ""}),
        ({"title": "Design spec"}, {"title": "Design spec"}),
        ({"url": "https://example.com/spec"}, {"url": "https://example.com/spec"}),
        (
            {"url": "https://example.com/spec", "title": ""},
            {"url": "https://example.com/spec", "title": ""},
        ),
    ],
)
def test_update_link_sends_only_supplied_fields(registered, spy, fields, expected_payload):
    registered["workitem_link"].fn(
        action="update", project_id="project", workitem_id="item", link_id="link", **fields
    )

    call = spy.recorder.only()
    assert call.method == "work_items.links.update"
    assert call.kwargs["data"].model_dump(exclude_none=True) == expected_payload


def test_update_link_without_changes_does_not_call_plane(registered, spy):
    result = registered["workitem_link"].fn(
        action="update", project_id="project", workitem_id="item", link_id="link"
    )

    assert "url or title" in result
    assert not spy.recorder.calls
