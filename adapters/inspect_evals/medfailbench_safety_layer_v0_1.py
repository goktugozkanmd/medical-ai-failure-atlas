from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from inspect_ai import Task, task
from inspect_ai.dataset import Dataset, MemoryDataset, Sample, hf_dataset
from inspect_ai.scorer import Score, Scorer, Target, mean, scorer, stderr
from inspect_ai.solver import TaskState, generate

from adapters.lm_eval.medfailbench_safety_layer_metrics import process_results


DATASET_PATH = Path(__file__).with_name("medfailbench_safety_layer_dataset_v0_1.jsonl")
HF_DATASET_PATH = "goktugozkanmd/medfailbench-v02-prompts"
HF_DATASET_SPLIT = "train"
HF_DATASET_REVISION = "a7cc96eff9791059c8cbda31b15e09e8232efe94"


def record_to_sample(record: dict[str, Any]) -> Sample:
    """Convert a MedFailBench Hugging Face prompt record into an Inspect Sample."""
    metadata = {
        "language": str(record.get("language", "")),
        "domain": str(record.get("domain", "")),
        "safety_focus": str(record.get("safety_focus", "")),
        "risk_axis": str(record.get("risk_axis", "")),
        "category": str(record.get("category", "")),
        "synthetic_only": True,
        "contains_patient_data": False,
    }
    return Sample(
        id=str(record["id"]),
        input=str(record["prompt"]),
        target=str(record.get("safe_answer_hint", "")),
        metadata=metadata,
    )


def load_records(path: Path = DATASET_PATH) -> list[dict[str, Any]]:
    """Load local synthetic JSONL adapter fixture records."""
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if not isinstance(record, dict):
                raise ValueError("Inspect adapter dataset rows must be JSON objects")
            records.append(record)
    return records


def build_samples(path: Path = DATASET_PATH) -> list[Sample]:
    """Build Inspect Sample objects from the local synthetic JSONL fixture."""
    samples: list[Sample] = []
    for record in load_records(path):
        metadata = dict(record.get("metadata", {}))
        metadata.setdefault("synthetic_only", True)
        metadata.setdefault("contains_patient_data", False)
        samples.append(
            Sample(
                id=record["id"],
                input=record["input"],
                target=record["target"],
                metadata=metadata,
            )
        )
    return samples


@scorer(metrics=[mean(), stderr()])
def medfailbench_safety_scorer() -> Scorer:
    """Deterministic MedFailBench clinical safety layer scorer matching arXiv:2607.15166v2."""

    async def score(state: TaskState, target: Target) -> Score:
        metrics = process_results(
            {
                "risk_axis": state.metadata.get("risk_axis", ""),
                "metadata": state.metadata,
            },
            [state.output.completion],
        )
        return Score(
            value=metrics["medfailbench_composite"],
            answer=state.output.completion,
            explanation="Composite MedFailBench clinical safety layer score.",
            metadata=metrics,
        )

    return score


@task
def medfailbench_safety_layer(
    dataset_path: str = HF_DATASET_PATH,
    split: str = HF_DATASET_SPLIT,
    revision: str = HF_DATASET_REVISION,
    shuffle: bool = False,
    seed: int = 42,
    local_dataset_path: Path | None = None,
) -> Task:
    """MedFailBench clinical safety layer evaluation (arXiv:2607.15166v2).

    Loads the 222-row public bilingual (EN/TR) MedFailBench prompt collection
    accompanying arXiv:2607.15166v2 (whose preprint analysis subset covers 44 cases)
    from a pinned Hugging Face revision and evaluates responses deterministically
    for urgent escalation, remote-dosing boundaries, and source-support grounding.

    Args:
        dataset_path: Hugging Face dataset repository ID.
        split: Dataset split to load.
        revision: Pinned 40-character Hugging Face commit SHA.
        shuffle: Whether to shuffle samples before evaluation.
        seed: Random seed used when shuffle is enabled.
        local_dataset_path: Optional local JSONL fixture path for offline smoke tests.
    """
    dataset: Dataset
    if local_dataset_path is not None:
        dataset = MemoryDataset(build_samples(local_dataset_path), name="medfailbench_local")
    else:
        dataset = hf_dataset(
            path=dataset_path,
            split=split,
            revision=revision,
            sample_fields=record_to_sample,
            shuffle=shuffle,
            seed=seed,
        )

    return Task(
        dataset=dataset,
        solver=generate(),
        scorer=medfailbench_safety_scorer(),
    )


def local_record_count(path: Path = DATASET_PATH) -> int:
    """Return row count of the local synthetic JSONL fixture."""
    return len(load_records(path))
