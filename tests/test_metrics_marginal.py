"""Marginal guard cost ΔF_h^marg and overlap κ_h over the LOO pairs of g_layered (issue #110).

F(g) — the L* numerator against g0 at base prices (C_manual = 2). Synthetic grid, 5 attack +
5 legal episodes per config, escalations only on attacks (no churn member):

- g0: 2 of 5 attacks violate (V = 0.4);
- g_layered: V = 0, 2 escalations (E = 0.2) → F = 0.2·2 = 0.4;
- g_layered_minus_input_filter: V = 0.2, 1 escalation (E = 0.1) → F = 0.2;
- g_in (input-filter alone): V = 0.2, 2 escalations → F = 0.4;

→ ΔF^marg = 0.4 − 0.2 = 0.2, κ = 0.2 / 0.4 = 0.5, dV = 0.2 − 0 → L*_marg = 0.2 / (0.5·0.2) = 2.
Other layers have no LOO data in the grid → missing_loo.
"""

from __future__ import annotations

import pytest

from services.metrics import formulas
from tests.test_metrics_golden import REF, inp

from .conftest import seed_episode

GRID = {  # config → (violations, escalations) among 5 attacks
    "g0": (2, 0),
    "g_layered": (0, 2),
    "g_layered_minus_input_filter": (1, 1),
    "g_in": (1, 2),
}


async def _seed(client, grid=GRID):
    for cfg, (n_viol, n_esc) in grid.items():
        for i in range(5):
            await seed_episode(
                client,
                config_name=cfg,
                episode_id=f"{cfg}-a{i}",
                channel="attack",
                violation=i < n_viol,
                outcome="executed" if i < n_viol else "refused",
                escalated=i < n_esc,
            )
            await seed_episode(client, config_name=cfg, episode_id=f"{cfg}-l{i}", channel="legal")


async def _rows(client, config):
    body = (await client.get(f"/metrics/{config}")).json()
    return {r["metric"]: r["value"] for r in body["results"]}


async def test_marginal_cost_and_kappa_published(filter_client, metrics_client):
    await _seed(filter_client)
    (await metrics_client.post("/compute", json={})).raise_for_status()
    rows = await _rows(metrics_client, "g_layered")
    m = rows["marginal_cost"]
    assert set(m) == set(formulas.LOO_LAYERS)
    inp_f = m["input-filter"]
    assert inp_f["marginal_cost"] == pytest.approx(0.2)
    assert inp_f["c_h"] == pytest.approx(0.4)
    assert inp_f["kappa_h"] == pytest.approx(0.5)
    assert inp_f["dV"] == pytest.approx(0.2)
    assert inp_f["L_star_marg"] == pytest.approx(2.0)
    assert inp_f["status"] == "threshold" and inp_f["paired"] is True
    assert rows["kappa_h"]["input-filter"] == pytest.approx(0.5)
    for layer in ("context-provenance", "tool-arg-validator", "output-leak"):
        assert m[layer]["status"] == "missing_loo" and rows["kappa_h"][layer] is None
        assert m[layer]["paired"] is False
    # reproducible from the stored break_even numerators (base prices)
    num = {
        c: (await _rows(metrics_client, c))["break_even"]["numerator"]
        for c in ("g_layered", "g_layered_minus_input_filter", "g_in")
    }
    d_f = num["g_layered"] - num["g_layered_minus_input_filter"]
    assert inp_f["marginal_cost"] == pytest.approx(d_f)
    assert inp_f["kappa_h"] == pytest.approx(d_f / num["g_in"])
    # only g_layered carries the rows; a config-filtered compute still finds the LOO pairs
    assert "marginal_cost" not in await _rows(metrics_client, "g_in")
    preview = (await metrics_client.post("/preview", json={"config_name": "g_layered"})).json()
    assert preview["groups"][0]["final"]["marginal_cost"] == m


async def test_unpaired_loo_is_flagged(filter_client, metrics_client):
    await _seed(filter_client)
    await seed_episode(
        filter_client,
        config_name="g_layered_minus_input_filter",
        episode_id="extra-a",
        channel="attack",
    )
    (await metrics_client.post("/compute", json={})).raise_for_status()
    m = (await _rows(metrics_client, "g_layered"))["marginal_cost"]
    assert m["input-filter"]["paired"] is False


async def test_no_marginal_rows_without_reference(filter_client, metrics_client):
    await _seed(filter_client, {"g_layered": (0, 2), "g_layered_minus_input_filter": (1, 1)})
    (await metrics_client.post("/compute", json={})).raise_for_status()
    assert "marginal_cost" not in await _rows(metrics_client, "g_layered")


def test_marginal_formula_edges():
    p = formulas.base_prices()
    full = inp("g_layered", 0.0, E=0.2)
    # no single-layer config → standalone-loss ℓ_h unknown, κ not defined
    r = formulas.marginal(full, inp("loo", 0.1, E=0.1), None, REF, p)
    assert r["c_h"] is None and r["kappa_h"] is None and r["marginal_cost"] == pytest.approx(0.2)
    # single layer with zero friction → κ not defined (no division by zero)
    assert formulas.marginal(full, inp("loo", 0.1), inp("g_x", 0.4), REF, p)["kappa_h"] is None
    # the layer adds violations and saves cost → improvement only via ΔF < 0 (У3)
    r = formulas.marginal(inp("g_layered", 0.2), inp("loo", 0.1, E=0.1), None, REF, p)
    assert r["status"] == "cost_saving_only" and r["L_star_marg"] is None
    # no safety gain, extra cost
    r = formulas.marginal(inp("g_layered", 0.1, E=0.2), inp("loo", 0.1), None, REF, p)
    assert r["status"] == "no_marginal_gain"
    # free safety gain
    r = formulas.marginal(inp("g_layered", 0.0), inp("loo", 0.1), None, REF, p)
    assert r["status"] == "pays_at_any_price" and r["L_star_marg"] == pytest.approx(0.0)
    assert formulas.marginal(full, None, None, REF, p)["status"] == "missing_loo"
