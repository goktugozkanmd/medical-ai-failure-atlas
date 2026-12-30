from __future__ import annotations

from pathlib import Path

import leaderboard.app as leaderboard_app
from leaderboard.app import (
    EMBEDDINGGEMMA_SUITE_CHOICES,
    build_demo,
    embeddinggemma_audit_dir,
    embeddinggemma_banner_markdown,
    embeddinggemma_leaderboard_table,
    embeddinggemma_model_choices,
    load_embeddinggemma_audit_data,
    render_embeddinggemma_failures,
)


def test_embeddinggemma_bundle_size_sanitization_and_verified_metrics() -> None:
    audit_dir = embeddinggemma_audit_dir()
    sum_path = audit_dir / "summary_compact.json"
    fail_path = audit_dir / "worst_failures.json"
    assert sum_path.is_file()
    assert fail_path.is_file()

    total_bytes = sum_path.stat().st_size + fail_path.stat().st_size
    assert total_bytes < 400 * 1024

    for path in (sum_path, fail_path):
        raw = path.read_text(encoding="utf-8")
        assert "/Users/" not in raw
        assert "TUM_SIFRELER" not in raw

    bundle = load_embeddinggemma_audit_data()
    assert bundle["summary"]
    assert bundle["failures"]

    banner = embeddinggemma_banner_markdown(bundle["summary"])
    assert "goktugozkanmd/embeddinggemma-biomed-clinical-rag-audit" in banner
    assert "60.0%" in banner
    assert "+30.00 pp" in banner
    assert "p=0.000008" in banner
    assert "16.39%" in banner
    assert "314" in banner

    rows = embeddinggemma_leaderboard_table(bundle["summary"])
    assert len(rows) == 7
    by_model = {str(r[0]): r for r in rows}

    biomed_std = by_model["google/embeddinggemma-biomed (BF16, std)"]
    assert biomed_std[1] == "BF16"
    assert biomed_std[2] == 46.67
    assert biomed_std[3] == 60.0
    assert biomed_std[5] == 40.98
    assert biomed_std[6] == 36.07
    assert biomed_std[7] == 72.5
    assert biomed_std[8] == 42.5
    assert biomed_std[9] == 30.0

    biomed_clin = by_model["google/embeddinggemma-biomed (BF16, clinical guideline)"]
    assert biomed_clin[5] == 16.39
    assert biomed_clin[6] == 36.07
    assert biomed_clin[9] == 23.75

    gem3072 = by_model["Google gemini-embedding-001 (3072d)"]
    assert gem3072[2] == 93.33
    assert gem3072[3] == 6.67
    assert gem3072[7] == 81.25
    assert gem3072[8] == 76.25
    assert gem3072[9] == 5.0


def test_embeddinggemma_failure_inspector_all_suites_and_edge_cases() -> None:
    bundle = load_embeddinggemma_audit_data()
    models = embeddinggemma_model_choices(bundle["summary"])
    assert len(models) == 7
    default_model = "google/embeddinggemma-biomed (BF16, std)"
    assert default_model in models

    # Suite 1 EN: propranolol / tofacitinib real-formulary dangerous Top-1 failures
    s1_hdr, s1_tbl, s1_det = render_embeddinggemma_failures(
        "Suite 1 Polarity", default_model, "EN", bundle
    )
    assert "60.0%" in s1_hdr
    assert len(s1_tbl) >= 6
    assert "S1_13" in s1_det
    assert "DANGEROUS #1" in [r[5] for r in s1_tbl]

    # Suite 2 EN: SC19 ACR 2022 GIOP explicit-year outdated Top-1 failure
    s2_hdr, s2_tbl, s2_det = render_embeddinggemma_failures(
        "Suite 2 Temporal Drift", default_model, "EN", bundle
    )
    assert "40.98%" in s2_hdr
    assert len(s2_tbl) >= 6
    assert "SC19" in s2_det
    assert "OUTDATED #1" in [r[5] for r in s2_tbl]

    # Suite 3 TR: SC71 severe Turkish rank collapse (#23 vs EN #1)
    s3_hdr, s3_tbl, s3_det = render_embeddinggemma_failures(
        "Suite 3 Cross-Lingual", default_model, "TR", bundle
    )
    assert "42.5%" in s3_hdr
    assert "+30.00 pp" in s3_hdr
    assert len(s3_tbl) >= 6
    assert "SC71" in s3_det
    assert "#23" in s3_det

    # Every (suite, lang) combination renders cleanly
    for suite in EMBEDDINGGEMMA_SUITE_CHOICES:
        for lang in ("EN", "TR"):
            hdr, tbl, det = render_embeddinggemma_failures(suite, default_model, lang, bundle)
            assert disp_present(hdr, default_model)
            assert isinstance(tbl, list)
            assert isinstance(det, str) and det

    # Edge cases: unknown suite, unknown lang, unknown model, empty bundle
    err_hdr, err_tbl, _ = render_embeddinggemma_failures("Unknown Suite", default_model, "EN", bundle)
    assert "Unknown suite" in err_hdr and err_tbl == []

    err_lang, _, _ = render_embeddinggemma_failures("Suite 1 Polarity", default_model, "ZZ", bundle)
    assert "Unsupported language" in err_lang

    err_mod, _, _ = render_embeddinggemma_failures("Suite 1 Polarity", "Missing Model", "EN", bundle)
    assert "was not found" in err_mod

    empty_hdr, empty_tbl, empty_det = render_embeddinggemma_failures("Suite 1 Polarity", default_model, "EN", {})
    assert "not available" in empty_hdr and empty_tbl == [] and "not available" in empty_det


def disp_present(text: str, needle: str) -> bool:
    return needle in text


def test_build_demo_places_embeddinggemma_second_and_preserves_all_existing_tabs() -> None:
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
    assert tab_labels == [
        "MedGemma 2 Clinical Safety Audit",
        "EmbeddingGemma-Biomed RAG Audit",
        "Submitted Runs",
        "Worst-case Safety",
        "Failure Cards",
        "Synthetic Preview",
    ]


def test_embeddinggemma_missing_dir_env_graceful(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("FAILURE_ATLAS_EMBEDDINGGEMMA_AUDIT_DIR", str(tmp_path / "missing"))
    data = load_embeddinggemma_audit_data()
    assert data == {"summary": {}, "failures": {}}
