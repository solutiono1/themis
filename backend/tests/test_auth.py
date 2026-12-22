"""Only a verified account token opens an account workspace."""

import httpx
import pytest

from app import auth
from app.config import settings

ALICE = "11111111-2222-3333-4444-555555555555"
BOB = "99999999-8888-7777-6666-555555555555"
ALICE_WORKSPACE = f"usr_{ALICE.replace('-', '')[:28]}"
CASES = "/api/v1/cases"


@pytest.fixture
def supabase(monkeypatch):
    """Fake Supabase that knows two tokens."""
    monkeypatch.setattr(settings, "supabase_url", "https://project.supabase.co")
    monkeypatch.setattr(settings, "supabase_publishable_key", "publishable")
    auth._token_cache.clear()
    state = {"down": False, "calls": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        state["calls"] += 1
        if state["down"]:
            raise httpx.ConnectError("down")
        user = {"Bearer alice": ALICE, "Bearer bob": BOB}.get(request.headers["authorization"])
        return httpx.Response(200, json={"id": user}) if user else httpx.Response(403, json={})

    real_client = httpx.AsyncClient
    monkeypatch.setattr(
        auth.httpx,
        "AsyncClient",
        lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw),
    )
    yield state
    auth._token_cache.clear()


def _as(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_account_cases_need_the_owners_token(api, supabase) -> None:
    demo = api.client.get("/api/v1/demos").json()["demos"][0]["id"]
    run = api.client.post(f"/api/v1/demos/{demo}/run", headers=_as("alice"))
    case_url = f"{CASES}/{run.json()['dossier']['case_id']}"

    # Cases saved before this change used the same workspace ID, so they stay reachable.
    assert len(api.store.list_cases(workspace_id=ALICE_WORKSPACE)) == 1
    assert api.client.get(case_url, headers=_as("alice")).status_code == 200

    for headers, status in (
        ({"X-Themis-Workspace": ALICE_WORKSPACE}, 401),
        (_as("bob"), 404),
        ({**_as("bob"), "X-Themis-Workspace": ALICE_WORKSPACE}, 404),
        (_as("forged"), 401),
        ({"Authorization": "Basic abc"}, 401),
    ):
        assert api.client.get(case_url, headers=headers).status_code == status
        assert api.client.delete(case_url, headers=headers).status_code == status

    assert api.client.delete(case_url, headers=_as("alice")).status_code == 200


def test_sign_in_check_fails_closed(api, supabase, monkeypatch) -> None:
    supabase["down"] = True
    assert api.client.get(CASES, headers=_as("alice")).status_code == 503
    monkeypatch.setattr(settings, "supabase_url", "")
    assert api.client.get(CASES, headers=_as("alice")).status_code == 503


def test_token_checks_are_cached(api, supabase) -> None:
    for _ in range(3):
        assert api.client.get(CASES, headers=_as("alice")).status_code == 200
    assert supabase["calls"] == 1


def test_requests_without_an_id_do_not_share_a_workspace(api) -> None:
    demo = api.client.get("/api/v1/demos").json()["demos"][0]["id"]
    first = api.client.post(f"/api/v1/demos/{demo}/run")
    assert api.client.get(CASES).json() == []
    own = {"X-Themis-Workspace": first.headers["X-Themis-Workspace"]}
    assert len(api.client.get(CASES, headers=own).json()) == 1


@pytest.mark.parametrize("workspace", ["default", "ws_short", "ws_bad chars here !!!!", "admin"])
def test_guessable_workspace_ids_are_refused(api, workspace) -> None:
    assert api.client.get(CASES, headers={"X-Themis-Workspace": workspace}).status_code == 401
