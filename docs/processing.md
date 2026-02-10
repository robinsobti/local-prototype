# QA Processing Contract

This file defines the current QA-only processing flow used by the orchestration
service.

## Interfaces
- `Retriever.retrieve(question: UserQuestion, top_k: int) -> list[RetrievedEvidence]`
- `AnswerGenerator.generate(question: UserQuestion, evidence: list[RetrievedEvidence]) -> str`
- `FallbackPolicy.evaluate(question, evidence, generated_answer) -> (use_fallback, reason, text, confidence)`

## Input Contract
- Input question is represented by `UserQuestion` with:
  - `text: str`
  - `age_months: int | None`
- Retrieval sources are trusted milestone documents loaded from
  `data/milestones` only.

## Output Contract
- Orchestration returns `AnswerResult` with:
  - `answer_text`
  - `strategy`
  - `evidence_ids`
  - `confidence`
  - `fallback_used`
  - `fallback_reason`

## Determinism Guarantees
- Retrieval ranking is deterministic.
- Fallback decisioning is rule-based and deterministic.
- Formatter output is deterministic for the same input.

## Current Implementation
- Retrieval:
  - `KeywordRetriever`
  - `AgeFilteredKeywordRetriever`
- Generation:
  - `TemplateAnswerGenerator`
- Safety:
  - `FallbackPolicy`
- Orchestration:
  - `QAOrchestrationService`
