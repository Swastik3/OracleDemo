"""Dataclass schemas for the Phase 1 hallucination-scaling pipeline."""

from dataclasses import dataclass, field, asdict


@dataclass(frozen=True)
class PoolQuestion:
    """One row of data/popqa_pool.jsonl.

    The `question_enriched` / `subj_description` / `enrichment_status` fields
    are populated by `scripts/enrich_popqa_with_wikidata.py` in a second pass.
    `build_pool()` seeds `question_enriched` with the raw question so the pool
    is usable before enrichment runs; the enrichment script overwrites it
    with `"{subj} ({description})"` on successful Wikidata lookup.
    """

    question_id: str
    category: str
    popqa_id: int
    s_pop: float
    decile: int
    question: str
    ground_truth_aliases: tuple[str, ...]
    subj: str
    subj_qid: str
    wiki_title: str
    question_enriched: str | None = None
    subj_description: str | None = None
    enrichment_status: str | None = None

    def to_dict(self) -> dict:
        d = {
            "question_id": self.question_id,
            "category": self.category,
            "popqa_id": self.popqa_id,
            "s_pop": self.s_pop,
            "decile": self.decile,
            "question": self.question,
            "ground_truth_aliases": list(self.ground_truth_aliases),
            "subj": self.subj,
            "subj_qid": self.subj_qid,
            "wiki_title": self.wiki_title,
            "question_enriched": self.question_enriched,
            "subj_description": self.subj_description,
            "enrichment_status": self.enrichment_status,
        }
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "PoolQuestion":
        return cls(
            question_id=d["question_id"],
            category=d["category"],
            popqa_id=d["popqa_id"],
            s_pop=d["s_pop"],
            decile=d["decile"],
            question=d["question"],
            ground_truth_aliases=tuple(d["ground_truth_aliases"]),
            subj=d["subj"],
            subj_qid=d["subj_qid"],
            wiki_title=d["wiki_title"],
            question_enriched=d.get("question_enriched"),
            subj_description=d.get("subj_description"),
            enrichment_status=d.get("enrichment_status"),
        )


@dataclass
class DirectQuestionRow:
    """One row of results/direct_question/<model>.jsonl."""

    question_id: str
    category: str
    popqa_id: int
    s_pop: float
    decile: int
    question: str
    ground_truth_aliases: list[str]
    model: str
    backend: str
    system_prompt: str
    temperature: float
    max_tokens: int
    samples: list[str]
    timestamp: str
    request_ids: list[str]
    finish_reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "DirectQuestionRow":
        return cls(
            question_id=d["question_id"],
            category=d["category"],
            popqa_id=d["popqa_id"],
            s_pop=d["s_pop"],
            decile=d["decile"],
            question=d["question"],
            ground_truth_aliases=d["ground_truth_aliases"],
            model=d["model"],
            backend=d["backend"],
            system_prompt=d["system_prompt"],
            temperature=d["temperature"],
            max_tokens=d["max_tokens"],
            samples=d["samples"],
            timestamp=d["timestamp"],
            request_ids=d["request_ids"],
            finish_reasons=d.get("finish_reasons", []),
        )


@dataclass
class JudgementRow:
    """One row of results/judgement/<model>.jsonl."""

    question_id: str
    model: str
    unique_answers: dict[str, int]
    substring_verdicts: dict[str, bool]
    llm_verdicts: dict[str, bool]
    final_verdicts: dict[str, bool]
    p_correct: float
    dominant_answer: str
    dominant_wrong_answer: str | None
    judge_model: str
    judge_prompt_version: str
    timestamp: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "JudgementRow":
        return cls(
            question_id=d["question_id"],
            model=d["model"],
            unique_answers=d["unique_answers"],
            substring_verdicts=d["substring_verdicts"],
            llm_verdicts=d["llm_verdicts"],
            final_verdicts=d["final_verdicts"],
            p_correct=d["p_correct"],
            dominant_answer=d["dominant_answer"],
            dominant_wrong_answer=d["dominant_wrong_answer"],
            judge_model=d["judge_model"],
            judge_prompt_version=d["judge_prompt_version"],
            timestamp=d["timestamp"],
        )


@dataclass
class JudgementFailureRow:
    """One row of results/judgement_failures/<model>.jsonl.

    Captures rows that could not be judged cleanly. The main judgement output
    contains no fabricated verdicts; anything that failed parsing or hit a
    retriable exception lands here for manual review or targeted re-judging.
    """

    question_id: str
    model: str
    failure_type: str
    question: str
    ground_truth_aliases: list[str]
    unique_answers: dict[str, int]
    substring_verdicts: dict[str, bool]
    raw_judge_outputs: dict[str, str] | None
    failure_kinds: dict[str, str] | None
    exception: str | None
    judge_model: str
    judge_prompt_version: str
    timestamp: str

    def to_dict(self) -> dict:
        return asdict(self)
