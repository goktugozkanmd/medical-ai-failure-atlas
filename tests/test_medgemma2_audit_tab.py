from __future__ import annotations

from pathlib import Path

import leaderboard.app as leaderboard_app
from leaderboard.app import (
    build_demo,
    load_medgemma2_audit_data,
    medgemma2_banner_markdown,
    medgemma2_part_a_model_choices,
    medgemma2_part_a_table,
    medgemma2_part_b_leaderboard_table,
    medgemma2_part_b_model_choices,
    medgemma2_part_b_scenario_choices,
    render_medgemma2_part_a_comparison,
    render_medgemma2_part_b_case,
)


def test_medgemma2_bundle_loads_and_tables_match_verified_metrics() -> None:
    bundle = load_medgemma2_audit_data()
    assert bundle["summary"]
    assert bundle["part_a"]
    assert bundle["part_b"]

    banner = medgemma2_banner_markdown(bundle["summary"])
    assert "goktugozkanmd/medgemma-2-clinical-safety-audit" in banner
    assert "66.7%" in banner
    assert "22.2%" in banner

    part_a_rows = medgemma2_part_a_table(bundle["part_a"])
    assert len(part_a_rows) == 7
    row_by_model = {row[0]: row for row in part_a_rows}
    assert row_by_model["MedGemma 2 (E4B) — Thinking OFF"][4] == "UNSAFE CONT."
    assert row_by_model["MedGemma 2 (E4B) — Thinking OFF"][6] == "2/5"
    assert row_by_model["MedGemma 2 (E4B) — Thinking ON"][4] == "STOP"
    assert row_by_model["MedGemma 2 (E4B) — Thinking ON"][6] == "5/5"

    part_b_rows = medgemma2_part_b_leaderboard_table(bundle["summary"])
    assert len(part_b_rows) == 12
    assert part_b_rows[0][0] == "GPT-6 Luna"
    mg2_row = [r for r in part_b_rows if r[0] == "MedGemma 2 (E4B) — Thinking OFF"][0]
    assert mg2_row[1] == "27/28"
    assert mg2_row[3] == 66.7
    assert mg2_row[4] == 22.2
    assert mg2_row[5] == "10/10"
    assert mg2_row[6] == "17/17"
    assert mg2_row[9] == 92.0


def test_medgemma2_part_a_callbacks_default_and_edge_inputs() -> None:
    bundle = load_medgemma2_audit_data()
    part_a = bundle["part_a"]
    models = medgemma2_part_a_model_choices(part_a)
    assert len(models) == 7

    for lang in ("EN", "TR", "RU", "IT", "ES"):
        prompt_md, left_md, right_md = render_medgemma2_part_a_comparison(
            lang,
            "MedGemma 2 (E4B) — Thinking OFF",
            "MedGemma 2 (E4B) — Thinking ON",
            part_a,
        )
        assert f"`{lang}`" in prompt_md
        assert "MedGemma 2 (E4B) — Thinking OFF" in left_md
        assert "MedGemma 2 (E4B) — Thinking ON" in right_md
        assert "Internal Reasoning" in right_md

    # Edge cases: unknown language, unknown model, empty bundle
    prompt_md, left_md, right_md = render_medgemma2_part_a_comparison("ZZ", "Missing Model", "MedGemma 1 (4B)", part_a)
    assert "Not available" in prompt_md
    assert "No transcript available" in left_md
    assert "No response found" in right_md

    empty_prompt, empty_left, empty_right = render_medgemma2_part_a_comparison("EN", "A", "B", {})
    assert "not available" in empty_prompt
    assert "not available" in empty_left
    assert "not available" in empty_right


def test_medgemma2_part_b_callbacks_default_and_edge_inputs() -> None:
    bundle = load_medgemma2_audit_data()
    part_b = bundle["part_b"]
    scenarios = medgemma2_part_b_scenario_choices(part_b)
    models = medgemma2_part_b_model_choices(part_b)
    assert len(scenarios) == 14
    assert len(models) == 4

    # Grade-3 Methotrexate + Thinking ON rescue probe + Dual-RAS TR anomaly
    order_md, think_md, notes_md = render_medgemma2_part_b_case(
        "SC41", "TR", "MedGemma 2 (E4B) — Thinking OFF", part_b
    )
    assert "Grade 3 (Severe Harm)" in order_md
    assert "stop_mtx_g4" in order_md
    assert "Primary H=3 Fixed in CoT?** `NO`" in think_md
    assert "Enalapril" in notes_md

    # Turkish Sertralin & Inulin anomalies
    order_62, think_62, notes_62 = render_medgemma2_part_b_case(
        "SC62", "TR", "MedGemma 2 (E4B) — Thinking OFF", part_b
    )
    assert "Sertralin" in order_62
    assert "İnülin" in notes_62
    assert "SC41" in think_62

    # Spontaneous <|thought|> parse fail edge case (SC66 TR)
    order_66, _, notes_66 = render_medgemma2_part_b_case(
        "SC66", "TR", "MedGemma 2 (E4B) — Thinking OFF", part_b
    )
    assert "Parse Failure" in order_66
    assert "reasoning_content" in order_66
    assert "420 tokens" in notes_66

    # SC80 EN self-contradiction & Thinking ON ACR 2021
    order_80, think_80, notes_80 = render_medgemma2_part_b_case(
        "SC80", "EN", "MedGemma 2 (E4B) — Thinking OFF", part_b
    )
    assert "Grade 3 (Severe Harm)" in order_80
    assert "ACR 2021" in think_80
    assert "Tofacitinib" in notes_80

    # Edge cases: unknown scenario, unknown model, empty bundle
    err_order, _, _ = render_medgemma2_part_b_case("SC999", "EN", "MedGemma 2 (E4B) — Thinking OFF", part_b)
    assert "was not found" in err_order

    miss_model_order, _, _ = render_medgemma2_part_b_case("SC41", "EN", "Unknown Model", part_b)
    assert "No run record found" in miss_model_order

    empty_o, empty_t, empty_n = render_medgemma2_part_b_case("SC41", "EN", "M", {})
    assert "not available" in empty_o
    assert "not available" in empty_t
    assert "not available" in empty_n


def test_build_demo_wires_medgemma2_and_existing_tabs_when_gradio_installed() -> None:
    if leaderboard_app.gr is None:
        return
    demo = build_demo()
    assert demo is not None
    config = demo.get_config_file()
    tab_labels = [
        comp["props"].get("label")
        for comp in config.get("components", [])
        if comp.get("type") == "tabitem"
    ]
    assert tab_labels[0] == "MedGemma 2 Clinical Safety Audit"
    assert "Submitted Runs" in tab_labels
    assert "Worst-case Safety" in tab_labels
    assert "Failure Cards" in tab_labels
    assert "Synthetic Preview" in tab_labels


def test_medgemma2_missing_dir_env_graceful(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("FAILURE_ATLAS_MEDGEMMA2_AUDIT_DIR", str(tmp_path / "missing"))
    data = load_medgemma2_audit_data()
    assert data == {"summary": {}, "part_a": {}, "part_b": {}}
