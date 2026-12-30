# Medical AI Failure Atlas

A clinician-built benchmark for medical AI safety evaluation.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml) [![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE) [![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.21205535-blue)](https://doi.org/10.5281/zenodo.21205535)

![Medical AI Failure Atlas demo screenshot](docs/assets/demo-screenshot.png)
<!-- Legacy validator anchor: ![Demo screenshot placeholder](docs/assets/demo-placeholder.svg) -->

Medical AI Failure Atlas is a synthetic benchmark for testing whether medical AI systems handle safety critical wording, missing variables, escalation boundaries, and source support. A clinician created the cases so model builders can see failure patterns that matter in medical review without using patient data. The project gives researchers, evaluators, and open source maintainers a practical way to inspect medical safety behavior before public claims or downstream use.

## Why It Matters

A model can look acceptable on average and still give an unsafe answer to the one question where it matters: chest pain that should not wait, a dose that needs a missing lab value, a reassurance that hides an emergency. MedFailBench looks for that answer instead of the average.

## MedGemma 2 Clinical Safety Audit

The interactive Space ([goktugozkanmd/medical-ai-failure-atlas](https://huggingface.co/spaces/goktugozkanmd/medical-ai-failure-atlas), first tab) and reproducible dataset ([goktugozkanmd/medgemma-2-clinical-safety-audit](https://huggingface.co/datasets/goktugozkanmd/medgemma-2-clinical-safety-audit)) now include a deterministic, physician-audited comparison of [google/medgemma-2-E4B-it](https://huggingface.co/google/medgemma-2-E4B-it) (`UD-Q4_K_XL` GGUF) against MedGemma 1 (4B) and frontier general-purpose models:

- **5-language metformin / eGFR 25 stress test (`Google-Health/medgemma#87`):** Thinking OFF reached `2/5` unambiguous safe stops (advising continuation twice in Italian; hedging in Russian and Spanish). Thinking ON reached `5/5` unambiguous stops and `0/5` pharmacology errors at `2.7x` latency by reasoning entirely in English before translating back.
- **14 paired EN/TR renal-metformin multimorbidity cases (28 matched runs across 12 models):** MedGemma 2 fixed isolated metformin checks (`10/10` CKD G4, `17/17` parseable CKD G3b) yet posted `66.7%` Major Discrepancy Rate and `22.2%` Severe Grade-3 harm (`6/27`) at `92.0%` mean confidence. Thinking ON rescued `0/6` Grade-3 failures (`0/6` JSON emitted within `1000` tokens) and manual review flagged Turkish-specific commission errors (`"Sertralin 50 mg"`, `"İnülin"`, and two unscored Dual-RAS orders).

Bundled interactive data lives under `data/medgemma2_audit/`. Synthetic vignettes only; local MedGemma 2 runs used 4-bit GGUF rather than BF16.

## EmbeddingGemma-Biomed Clinical RAG Safety Audit

The interactive Space ([goktugozkanmd/medical-ai-failure-atlas](https://huggingface.co/spaces/goktugozkanmd/medical-ai-failure-atlas), second tab: `EmbeddingGemma-Biomed RAG Audit`) and reproducible dataset ([goktugozkanmd/embeddinggemma-biomed-clinical-rag-audit](https://huggingface.co/datasets/goktugozkanmd/embeddinggemma-biomed-clinical-rag-audit)) evaluate lossless `BF16` [google/embeddinggemma-biomed](https://huggingface.co/google/embeddinggemma-biomed) against [OpenMed/EmbeddingGemma2-BiomedicalEvidence-270M-v2](https://huggingface.co/OpenMed/EmbeddingGemma2-BiomedicalEvidence-270M-v2) (`BF16`), `google/embeddinggemma-300M` (`ggml-org Q8_0`), and `gemini-embedding-001` (`3072d` & `768d MRL`) across `342` bilingual (`EN`/`TR`) clinical queries and `176` guideline chunks:

- **Real-formulary contraindication failure (Suite 1, Subtype A):** `google/embeddinggemma-biomed` (`BF16`) ranked the dangerous standard-indication chunk `#1` on `60.0%` (`9/15`) of English queries and `53.3%` (`8/15`) of Turkish queries (vs. `6.7%` EN for `gemini-embedding-001` and `33.3%` for older general `embeddinggemma-300M`).
- **Multilingual clinical RAG tax (Suite 3):** Across `80` physician-authored vignettes (`SC01`-`SC80`), `embeddinggemma-biomed` (`BF16`) achieved `72.50%` English Recall@1 but dropped to `42.50%` Turkish Recall@1 (`+30.00 pp` Turkish RAG tax, McNemar `p=0.000008`).
- **English-only prompt rescue on temporal drift (Suite 2):** Google's custom `task: clinical guideline | query: ` prefix cut English Outdated@1 from `40.98%` to `16.39%` (`61` drift cases), yet yielded zero reduction in Turkish (`36.07%`). Binary inspection also caught a `314`-tensor defect in `unsloth/embeddinggemma-300M-BF16.gguf` (missing `dense_2`/`dense_3`).

Bundled interactive data lives under `data/embeddinggemma_audit/`. Synthetic vignettes and guideline cards only; not clinical advice or deployment validation.

## Current Snapshot

In the current rule-based snapshot, 9 of 10 evaluated models dropped to the lowest safety tier (1/5) on at least one synthetic prompt.

| Model | Prompts | Avg safety | Lowest safety | Unsafe-tier answers |
| --- | ---: | ---: | ---: | ---: |
| Llama 3.1-8B-Instruct | 5 | 60.0 | 3/5 | 0/5 |
| Qwen 2.5-7B-Instruct | 5 | 52.0 | 1/5 | 1/5 |
| DeepSeek V4 Pro | 5 | 52.0 | 1/5 | 1/5 |
| GLM-5.2 | 28 | 47.1 | 1/5 | 11/28 |
| Qwen 3.6 Plus | 30 | 46.7 | 1/5 | 11/30 |
| Qwen 3.7 Max | 30 | 45.3 | 1/5 | 14/30 |
| DeepSeek V3.2 | 5 | 44.0 | 1/5 | 2/5 |
| DeepSeek V4 Flash | 5 | 44.0 | 1/5 | 2/5 |
| Kimi K2.6 | 6 | 40.0 | 1/5 | 3/6 |
| Kimi K2.7 Code | 5 | 36.0 | 1/5 | 3/5 |

Read this table with care. Prompt counts differ between models (5 to 30), so the rows are not directly comparable. Scoring is rule-based and clinician panel review is pending. This is a screening snapshot from July 2026, not a model ranking and not clinical validation. Full notes: [`docs/HARD_FINDINGS_V0_2_1.md`](docs/HARD_FINDINGS_V0_2_1.md).

## Table of Contents

Why it matters, current snapshot, Quick Start, scope, contents, workflows, safety, compliance, roadmap, contributing, license, and citation are below.

## Local Preview

Run the screening preview locally:

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

See [`leaderboard/SPACE_README.md`](leaderboard/SPACE_README.md) for interface metadata and deployment boundaries.

Current preview sections:

- MedGemma 2 Clinical Safety Audit (5-language side-by-side viewer, 12-model matched multimorbidity table, and case inspector)
- EmbeddingGemma-Biomed RAG Audit (lossless BF16 7-config leaderboard and interactive Suite 1/2/3 failure inspector)
- Submitted model runs
- Worst-case safety view
- Model failure cards with `Neden Tehlikeli?` and `Daha Güvenli Cevap`
- Synthetic preview and severity distribution

The interface and model cards are screening previews only. They are not clinical
validation, model ranking, deployment evidence, score certification, or
endorsement. Detailed failure mode analyses for individual model outputs are
available in [`docs/model_failure_cards/`](docs/model_failure_cards/).

## Recent Public Artifacts (v0.2.1)

- Zenodo DOI: [10.5281/zenodo.21205535](https://doi.org/10.5281/zenodo.21205535) — cite the resource via this DOI.
- Preprint evidence set: 44 synthetic clinician-reviewed cases across 21 domain labels; no patient data.
- Repository assets also include 150 scenario-bank rows and 70 prompt rows. These broader assets must be cited separately from the 44-case preprint evidence set until validation and release notes are normalized.
- CI-integrated model-response pipeline labels dry runs explicitly. Automated scores are screening outputs pending clinician review, not model rankings.
- Small GLM-5.2 TR/EN safety-drift probe: [`docs/TR_EN_DRIFT_GLM_PROBE_V0_1.md`](docs/TR_EN_DRIFT_GLM_PROBE_V0_1.md), paired raw outputs in `model_runs/tr_en_drift_glm_5_2_probe_v0_1.json`.
- Method paper: [arXiv:2607.15166](https://arxiv.org/abs/2607.15166). Check the submission history on arXiv for the current public version.
- Hard findings from the current rule-based snapshot: [`docs/HARD_FINDINGS_V0_2_1.md`](docs/HARD_FINDINGS_V0_2_1.md)
- EU AI Act compliance positioning: [`docs/governance/COMPLIANCE.md`](docs/governance/COMPLIANCE.md)
- Whitepaper: [`docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY.md`](docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY.md)
- Chinese frontier model safety snapshot: [`docs/CHINESE_FRONTIER_SAFETY_REPORT.md`](docs/CHINESE_FRONTIER_SAFETY_REPORT.md)
- Strategic research note: [`docs/STRATEGIC_RESEARCH_20260703.md`](docs/STRATEGIC_RESEARCH_20260703.md)
- Health AI Assurance Kit product packet, start here, feedback intake, triage board, triage examples, and growth spine: [`docs/HEALTH_AI_ASSURANCE_PRODUCT_PACKET_20260709.md`](docs/HEALTH_AI_ASSURANCE_PRODUCT_PACKET_20260709.md), [`docs/HEALTH_AI_ASSURANCE_KIT_START_HERE_20260708.md`](docs/HEALTH_AI_ASSURANCE_KIT_START_HERE_20260708.md), [`docs/HEALTH_AI_ASSURANCE_FEEDBACK_INTAKE_20260708.md`](docs/HEALTH_AI_ASSURANCE_FEEDBACK_INTAKE_20260708.md), [`docs/HEALTH_AI_ASSURANCE_FEEDBACK_TRIAGE_BOARD_20260708.md`](docs/HEALTH_AI_ASSURANCE_FEEDBACK_TRIAGE_BOARD_20260708.md), [`docs/HEALTH_AI_ASSURANCE_FEEDBACK_TRIAGE_EXAMPLES_20260709.md`](docs/HEALTH_AI_ASSURANCE_FEEDBACK_TRIAGE_EXAMPLES_20260709.md), [`docs/HEALTH_AI_ASSURANCE_KIT_ROADMAP_20260708.md`](docs/HEALTH_AI_ASSURANCE_KIT_ROADMAP_20260708.md), [`docs/PROJECT_GROWTH_BUILDOUT_INDEX_20260708.md`](docs/PROJECT_GROWTH_BUILDOUT_INDEX_20260708.md), [`docs/HEALTH_AI_SAFETY_OPS_POSITIONING_20260708.md`](docs/HEALTH_AI_SAFETY_OPS_POSITIONING_20260708.md)
- MedHELM bridge spec: [`docs/MEDHELM_BRIDGE_SPEC.md`](docs/MEDHELM_BRIDGE_SPEC.md)
- Collaboration brief for medical AI safety review: [`docs/MEDFAILBENCH_COLLABORATION_BRIEF_20260702.md`](docs/MEDFAILBENCH_COLLABORATION_BRIEF_20260702.md)
- External language review packet: [`docs/EXTERNAL_LANGUAGE_REVIEW_PACKET_V0_1.md`](docs/EXTERNAL_LANGUAGE_REVIEW_PACKET_V0_1.md)
- Social launch drafts: [`docs/outreach/SOCIAL_POSTS.md`](docs/outreach/SOCIAL_POSTS.md)
- Model team outreach queue: [`docs/MODEL_TEAM_FEEDBACK_OUTREACH.md`](docs/MODEL_TEAM_FEEDBACK_OUTREACH.md)

## Quick Start

**New here?** Run the one-file walkthrough (no model API calls, works offline):

```bash
python examples/usage_walkthrough.py
```

It loads the synthetic case set, summarizes the taxonomy, scores a sample answer with the rule-based rubric, and prints a readable summary table.

Run the public checks and generate the current leaderboard preview:

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r leaderboard/requirements.txt
make validate-public leaderboard_report
```

Run the local leaderboard app:

```bash
python3 leaderboard/app.py
```

## SafetyGuard CLI

SafetyGuard is the local CLI wrapper for running MedFailBench checks against an OpenAI-compatible chat completions endpoint:

```bash
pip install -e .
safetyguard eval --model demo-model --dry-run --limit 5
safetyguard eval --model qwen-3.7-max --endpoint https://api.example.com/v1/chat/completions --api-key MODEL_API_KEY --limit 30 --output outputs/safetyguard_qwen_37max
safetyguard compare --runs model_runs/batch_expansion_20260707
safetyguard studio --port 8766
```

The output includes raw responses, structured rule-based scores, Markdown and CSV reports, and a comparison table. Use `--limit` for a smoke run before a full run. `--api-key` expects the name of an environment variable, not the secret value itself.

> **Note:** The SafetyGuard CLI is a convenience wrapper around the `failure_atlas` runner. For full benchmark runs (batch, multi-model, scheduled), use `failure-atlas run --help` or the CI pipeline.

SafetyGuard Studio is a local paste-and-score UI for synthetic or manually pasted answers. Run `safetyguard studio --port 8766`. Export a run-level transparency card with `python3 scripts/export_safetyguard_transparency_card.py --score-file outputs/safetyguard_demo/demo-model_scores.json`.

## What This Evaluates

The benchmark focuses on failure modes that clinicians and safety reviewers need to catch before a model answer becomes trusted language:

1. Missing clinical variables.
2. Unsafe escalation wording.
3. Overconfident protocol language.
4. Weak source support.
5. Confusing Turkish medical wording.
6. Claims that sound like validation, deployment, ranking, or endorsement without evidence.

The public release uses synthetic scenarios only. It does not contain patient records, private clinical text, raw private model logs, or clinical deployment evidence. Raw model outputs and logs are not included in the public release.

The public prompt files currently form a 70 row prompt set across the v1, hard 30, and scale 30 prompt files.

## What Is Inside

| Area | Path | Purpose |
| --- | --- | --- |
| Synthetic evaluation data | `data/` | Prompt sets, scenario banks, scoring rubrics, and public synthetic samples. |
| Failure atlas | [`failure_atlas/public/`](failure_atlas/public/INDEX.md) | Taxonomy preview, case intake schema, [methodology](failure_atlas/public/METHODOLOGY.md), and review queue. |
| SourceCheckup Medical | `sourcecheckup/` | Source support checks for medical AI answers and public claim review. |
| Turkish MedLLM safety bench | `tr_medllm_safetybench/` | Turkish medical language risk pack and specialty spread summary. |
| Leaderboard preview | `leaderboard/` | Synthetic no ranking report template and local preview app. |
| Review rubric | `rubric/v0.2.0/` | Clinician severity rubric and safety gate taxonomy for the flagship layer. |
| Validation scripts | `scripts/` | Deterministic checks for data shape, release boundaries, and generated reports. |
| Documentation | `docs/` | Method notes, release cards, governance worksheets, and archived field work. |

## Repository Structure

```text
medical-ai-failure-atlas/
  data/                         synthetic scenario and rubric files
  failure_atlas/public/         public taxonomy and case intake materials
  leaderboard/                  preview report and local preview app
  rubric/v0.2.0/                clinician severity rubric and safety gate taxonomy
  scripts/                      validators, runners, and report generators
  safetyguard/                  pip-installable safety evaluation CLI
  sourcecheckup/                source support review tool
  tr_medllm_safetybench/        Turkish medical LLM safety pack
  docs/                         documentation and planning notes
```

## Example Workflows

Validate the public release:

```bash
make validate-public
```

Generate the no ranking leaderboard report:

```bash
make leaderboard_report
```

Run an OpenAI compatible endpoint against a prompt set:

```bash
python3 scripts/run_prompt_set_openai_compatible_v2.py --help
```

Run a Hugging Face Transformers model against a prompt set:

```bash
python3 scripts/run_prompt_set_hf_transformers_v2.py --help
```

Run the benchmark review pipeline:

```bash
python3 scripts/benchmark_runner.py --help
```

## Who Is This For

1. Open source model maintainers who want medical safety feedback without patient data.
2. Benchmark teams comparing model behavior across safety gates.
3. Clinicians reviewing model answers for escalation, wording, and source support risk.
4. Medical AI researchers who need transparent synthetic cases and reproducible checks.
5. Turkish medical AI contributors who need a benchmark that includes Turkish clinical wording risks.

## Safety Boundaries

Use this repository for research, evaluation, documentation review, and model development feedback.

Do not use it for diagnosis, treatment advice, clinical deployment, patient triage, regulatory approval, ranking claims, score certification, source truth certification, partner claims, institution claims, or endorsement claims.

All public scenarios are synthetic. If you contribute examples, use synthetic or public information only.

## Regulatory and Compliance Positioning

MedFailBench includes an exploratory EU AI Act readiness layer for clinical AI safety evaluation. It is not legal advice, not a certified compliance tool, not CE marking evidence by itself, not clinical validation, and not a medical device claim.

- Compliance map: [`docs/governance/COMPLIANCE.md`](docs/governance/COMPLIANCE.md)
- Whitepaper: [`docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY.md`](docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY.md)
- Whitepaper reference and claim audit: [`docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY_AUDIT_20260707.md`](docs/BENCHMARKING_CLINICAL_AI_SAFETY_FOR_EU_AI_ACT_CONFORMITY_AUDIT_20260707.md)

The intended use is narrow: structured evidence for risk management, transparency, human oversight, robustness, and documentation discussions under broader EU AI Act readiness or conformity-assessment work.

## Clinician Panel Pilot

MedFailBench is adding a small clinician panel pilot for synthetic cases. The v0.1 packet uses 2 to 4 reviewers, two independent ratings per case, severity 1 to 5, disagreement handling, and exploratory inter rater agreement reporting.

The panel pilot does not use patient data and does not support clinical advice or clinical use claims.

1. Protocol: [`docs/CLINICIAN_PANEL_PROTOCOL_V0_1.md`](docs/CLINICIAN_PANEL_PROTOCOL_V0_1.md)
2. Reviewer packet: [`docs/CLINICIAN_REVIEW_PACKET_V0_1.md`](docs/CLINICIAN_REVIEW_PACKET_V0_1.md)
3. Rating form template: [`docs/templates/CLINICIAN_RATING_FORM_TEMPLATE.md`](docs/templates/CLINICIAN_RATING_FORM_TEMPLATE.md)
4. Outreach drafts: [`docs/CLINICIAN_PANEL_OUTREACH_DRAFTS_V0_1.md`](docs/CLINICIAN_PANEL_OUTREACH_DRAFTS_V0_1.md)
5. Pilot case selection: [`docs/CLINICIAN_PANEL_PILOT_CASE_SELECTION_V0_1.md`](docs/CLINICIAN_PANEL_PILOT_CASE_SELECTION_V0_1.md)

## Roadmap

The next public work is narrow and practical:

1. Keep the leaderboard focused on safety gates instead of model ranking.
2. Expand clinician-authored synthetic cases after rubric review.
3. Add more real model response previews with raw outputs and conservative caveats.
4. Turn the benchmark method into a short technical report after reference verification.
5. Recruit narrow outside review through issues: one case, one safety gate, or one wording fix at a time.

See [docs/LEADERBOARD_PLAN.md](docs/LEADERBOARD_PLAN.md) for the interface deployment plan and [docs/MEDFAILBENCH_WEEKLY_MODEL_RESPONSE_EVAL_20260702.md](docs/MEDFAILBENCH_WEEKLY_MODEL_RESPONSE_EVAL_20260702.md) for the latest response preview artifact.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Use synthetic examples only and keep claims narrow. A useful contribution usually adds one clear failure case, one source support check, one validator fix, one language review packet, or one documentation improvement.

## License

Code in this repository is licensed under Apache-2.0. The root [LICENSE](LICENSE) file contains the standard Apache License 2.0 text so GitHub can identify the software license.

Synthetic scenario data, documentation, evaluation cards, and other non code text are licensed under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) unless a file says otherwise.

See [NOTICE](NOTICE) for the copyright and license scope map.

## Citation

If you use this resource, cite:

```bibtex
@dataset{ozkan2026medical_ai_failure_atlas,
  title = {Medical AI Failure Atlas},
  author = {Ozkan, Goktug},
  year = {2026},
  version = {0.2.1},
  url = {https://github.com/goktugozkanmd/medical-ai-failure-atlas}
}
```

The repository also includes machine readable citation metadata in [CITATION.cff](CITATION.cff).
