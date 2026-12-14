"""Project creation sends the initial feature configuration in one request."""

import asyncio
from types import SimpleNamespace

import pytest
from fastmcp import Client, FastMCP
from plane.api.projects import Projects

from plane_mcp.middleware import ValidateActionArguments
from plane_mcp.tools import project


@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        ({}, {}),
        (
            {"modules": True, "cycles": False, "views": True, "pages": False, "intakes": True, "workitem_types": False},
            {
                "module_view": True,
                "cycle_view": False,
                "issue_views_view": True,
                "page_view": False,
                "intake_view": True,
                "is_issue_type_enabled": False,
            },
        ),
        ({"modules": False}, {"module_view": False}),
    ],
)
def test_create_project_sends_only_supplied_feature_flags(monkeypatch, flags, expected):
    requests = []
    projects = Projects(SimpleNamespace(retry=None))

    def post(endpoint, payload):
        requests.append((endpoint, payload))
        return payload

    monkeypatch.setattr(projects, "_post", post)
    monkeypatch.setattr(project, "get_plane_client_context", lambda: (SimpleNamespace(projects=projects), "acme"))
    mcp = FastMCP("project-create")
    mcp.add_middleware(ValidateActionArguments())
    project.register(mcp)

    async def run():
        async with Client(mcp) as client:
            return await client.call_tool(
                "project", {"action": "create", "name": "Engineering", "identifier": "ENG", **flags}
            )

    result = asyncio.run(run())

    assert not result.is_error
    assert requests == [("acme/projects", {"name": "Engineering", "identifier": "ENG", **expected})]


def test_create_project_rejects_features_without_create_payload_fields():
    arguments = {"action": "create", "name": "Engineering", "identifier": "ENG", "epics": True}
    rejection = ValidateActionArguments().rejection("project", arguments)
    assert rejection and "does not take: epics" in rejection
