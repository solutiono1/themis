"""Scripted demo results must be labelled and must never appear in a real audit."""

import json

import pytest

from app.engine.demos import DEMO_SCENARIOS, SIMULATED_RESULTS

WS = {"X-Themis-Workspace": "ws_demo_test_workspace"}


@pytest.mark.parametrize("scenario", DEMO_SCENARIOS, ids=lambda s: s["id"])
def test_demo_runs_are_labelled(api, scenario) -> None:
    dossier = api.client.post(f"/api/v1/demos/{scenario['id']}/run", headers=WS).json()["dossier"]
    assert dossier["is_demo"] is True
    assert dossier["title"].startswith("[DEMO]")
    assert dossier["verdict"] == scenario["expected_verdict"]
    simulated = [s for s in dossier["subnet_trace"] if s["mode"] == "simulated"]
    assert {s["subnet_id"] for s in simulated} == set(SIMULATED_RESULTS[scenario["id"]])
    assert dossier["telemetry"]["simulated_subnets_count"] == len(simulated)
    assert all(f.startswith("[Simulated]") for s in simulated for f in s["flags"])


@pytest.mark.parametrize("scenario", DEMO_SCENARIOS, ids=lambda s: s["id"])
def test_api_callers_cannot_trigger_scripted_results(api, scenario) -> None:
    kind = "shipment" if scenario["workflow"] == "shipment_audit" else "claim"
    dossiers = [
        api.client.post(
            f"/api/v1/audit/{kind}",
            json={**scenario["payload"], **extra},
            headers={"X-Themis-Workspace": f"ws_demo_flag_test_{len(extra)}_{scenario['id']}"[:60]},
        ).json()["dossier"]
        for extra in ({}, {"demo_scenario": scenario["id"], "demo_id": scenario["id"]})
    ]
    assert dossiers[0]["risk_score"] == dossiers[1]["risk_score"]
    for dossier in dossiers:
        assert dossier["is_demo"] is False
        assert "imulated for" not in json.dumps(dossier)
        assert all(s["mode"] == "fallback" for s in dossier["subnet_trace"])
