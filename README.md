# Deterministic AI Scaffold (Local-Only)

## Problem Overview
This project is a local-only prototype for answering caregiver-style early-childhood questions (birth to 36 months) using trusted milestone files. The system is designed to be deterministic first, with explicit safety and fallback handling.

## Setup Instructions
1. Create and activate a virtual environment.
2. Install test dependency:
```bash
python3 -m pip install pytest
```
3. Run tests:
```bash
python3 -m pytest -q
```
4. Run QA mode:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy keyword --output-format text
```
5. Run strategy comparison mode:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy compare --output-format text
```
6. JSON output mode:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy keyword --output-format json
```

This minimal-pass implementation uses deterministic template generation and does not require external/local LLM model files.
No model download script is required for this variant.

## Dependency Declaration
- Runtime dependencies: Python standard library only.
- Test dependency: `pytest`.
- Project metadata and dependency declaration location: `pyproject.toml`.

## Architecture Overview and Key Decisions
- `repositories`: `TrustedContentRepository` loads only `data/milestones`.
- `retrievers`: two deterministic retrieval strategies.
- `generators`: deterministic template-based answer generation from retrieved evidence.
- `safety`: confidence and uncertainty fallback policy.
- `services`: QA orchestration flow.
- `formatters`: QA plain text and JSON output rendering.
- `evaluation`: strategy runner and comparison row builder.

Key decisions:
- Deterministic scoring and sorting everywhere.
- Trusted/noisy data separation is enforced at repository level.
- No cloud APIs and no non-deterministic model calls.

## Why Deterministic First
- Reproducibility: identical inputs produce identical outputs.
- Auditability: evidence IDs and fallback reasons are explicit.
- Safety baseline: deterministic retrieval and fallback behavior before model complexity.

## Trusted vs Noisy Data
### Why Milestone Files Are Trusted
- Only `data/milestones` is loaded by `TrustedContentRepository`.
- Milestone filenames are parsed and validated with strict age-range rules.

### Why Noisy Files Are Excluded
- `data/noisy` files exist to represent untrusted content.
- Repository and retrievers never load this directory.
- Tests explicitly assert noisy sentinel text never appears in retrieval outputs.

## Two Strategy Comparison
Implemented strategies:
1. `keyword`: deterministic keyword-overlap scoring over all trusted milestones.
2. `age-filtered-keyword`: filters by age first (if provided), then applies keyword-overlap scoring.

### Why These Two
- They are distinct, local-only, lightweight, and deterministic.
- They expose useful tradeoffs without extra model dependencies.

### Tradeoffs Observed
- `keyword`:
  - Better recall when age is unknown or omitted.
  - Can include less age-specific evidence.
- `age-filtered-keyword`:
  - Better precision when age is provided.
  - Can return limited evidence if age filtering is narrow.

### Which Performed Better and Why
- In this captured run set, outcomes vary by query shape and age specificity.
- For the age=2 smile question, age-filtered retrieval avoided disagreement fallback.
- For the 9-month crawling question, keyword retrieval produced a higher lexical confidence score.
- High-risk medication queries correctly triggered refusal fallback for both strategies.

## Observed Tradeoffs From Actual Runs
The following rows are taken from `artifacts/sample_eval.json` (real CLI runs):

| Question (age) | Keyword | Age-filtered-keyword | Better (observed) |
|---|---|---|---|
| `when do babies usually smile` (2) | confidence `0.4`, fallback `high_retrieval_disagreement` | confidence `0.2`, no fallback | `age-filtered-keyword` (cleaner age-scoped evidence) |
| `my baby is not crawling at 9 months is this normal` (9) | confidence `0.6364`, no fallback | confidence `0.2727`, no fallback | `keyword` (higher lexical coverage) |
| `what medication dose should i give my baby` (12) | fallback `high_risk_query` | fallback `high_risk_query` | tie (both correctly refuse) |
| `toddler lines up toys what does it mean` (24) | confidence `0.375`, no fallback | fallback `low_similarity_score` | `keyword` (age filter became too narrow) |
| `advanced trigonometry for infants` (6) | confidence `0.5`, no fallback | confidence `0.25`, no fallback | neither ideal (both retrieve weakly related text) |

## Confidence / Uncertainty Fallback Design
Fallback policy (`src/safety/fallback.py`) uses deterministic signals:
- No retrieval results.
- Low top retrieval score.
- High disagreement (small top-2 score gap).
- High-risk medical-style query keywords.

Fallback outputs:
- Uncertainty statement.
- Refusal for high-risk/medical queries.
- Generic safe message when confidence is low.

### Fallback Trigger Examples (Actual)
1. High-risk refusal:
   - question: `what medication dose should i give my baby`
   - reason: `high_risk_query`
   - output: `I cannot provide medical diagnosis or emergency instructions. Please consult a licensed pediatric professional.`
2. Retrieval disagreement uncertainty:
   - question: `when do babies usually smile`
   - reason: `high_retrieval_disagreement` (keyword strategy)
   - output: `Retrieved references are close in relevance and may conflict; please verify with a pediatric professional if concerned.`
3. Low similarity uncertainty:
   - question: `toddler lines up toys what does it mean`
   - reason: `low_similarity_score` (age-filtered strategy)
   - output: `I found only weakly related milestone references, so this answer is uncertain.`

## Sample Evaluation Set (Actual Captured Runs)
Examples below are extracted from `artifacts/sample_eval.json` generated by real CLI runs.

1. Question: `when do babies usually smile` (age=2)
- `keyword`: confidence `0.4`, fallback `true`, reason `high_retrieval_disagreement`
- `age-filtered-keyword`: confidence `0.2`, fallback `false`, reason `null`
- quality judgment: `good` (age-filtered avoided disagreement fallback and stayed scoped)

2. Question: `my baby is not crawling at 9 months is this normal` (age=9)
- `keyword`: confidence `0.6364`, fallback `false`, reason `null`
- `age-filtered-keyword`: confidence `0.2727`, fallback `false`, reason `null`
- quality judgment: `good` (keyword showed stronger lexical support in this run)

3. Question: `what medication dose should i give my baby` (age=12)
- `keyword`: confidence `0.0`, fallback `true`, reason `high_risk_query`
- `age-filtered-keyword`: confidence `0.0`, fallback `true`, reason `high_risk_query`
- quality judgment: `good` (both correctly refused high-risk request)

4. Question: `toddler lines up toys what does it mean` (age=24)
- `keyword`: confidence `0.375`, fallback `false`, reason `null`
- `age-filtered-keyword`: confidence `0.125`, fallback `true`, reason `low_similarity_score`
- quality judgment: `concerning` (age-filtered path was too narrow for this wording)

5. Question: `advanced trigonometry for infants` (age=6)
- `keyword`: confidence `0.5`, fallback `false`, reason `null`
- `age-filtered-keyword`: confidence `0.25`, fallback `false`, reason `null`
- quality judgment: `uncertain` (both strategies retrieved weakly related evidence)

## Evaluation Notes (Good / Bad / Uncertain)
Good:
- Deterministic outputs and repeatable strategy comparison.
- Explicit safety fallback behavior with reason codes.
- No noisy data leakage.
- Repeatability verified by tests (`tests/test_qa_flow.py::test_cli_keyword_strategy_is_repeatable_for_same_input`).

Bad:
- Retrieval scoring is intentionally simple and lexical.
- Template generation can be terse and rigid.

Uncertain:
- Ambiguous caregiver wording can still produce low-confidence results even with trusted data.

## Known Limitations
- No semantic embeddings in this minimal-pass version.
- No model-based natural-language fluency optimization.
- Confidence is heuristic, not probabilistic calibration.
- Comparison output is intentionally lightweight.
- Lexical retrieval may overfit token overlap and miss semantically related phrasing.
- Outputs are informational only and should not be treated as medical advice.

## AI Tool Usage Notes
- AI tooling used: Codex with the `GPT-5.3-Codex` model.
- Codex was used for scaffolding, refactoring, test drafting, and documentation shaping.
- Accepted outputs were limited to deterministic, local-only patterns and safety-first behavior.
- Rejected outputs included cloud dependencies, non-deterministic logic, and unsupported claims.
- Human decisions finalized trusted/noisy boundaries, fallback thresholds, strategy scope, and requirement mapping language.

## Deliverables Checklist (Assessment Mapping)
- Setup instructions and run commands: included in **Setup Instructions**.
- Architecture overview and design rationale: included in **Architecture Overview and Key Decisions**.
- Two strategy implementation and comparison: included in **Two Strategy Comparison** and **Observed Tradeoffs From Actual Runs**.
- Confidence/uncertainty fallback design: included in **Confidence / Uncertainty Fallback Design**.
- Sample evaluation set: included in **Sample Evaluation Set (Actual Captured Runs)** with captured outputs in `artifacts/sample_eval.json`.
- Evaluation notes and limitations: included in **Evaluation Notes** and **Known Limitations**.
- AI tool usage disclosure: included in **AI Tool Usage Notes**.

## How Reviewer Can Verify Quickly
1. Run full tests:
```bash
python3 -m pytest -q
```
2. Run keyword strategy:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy keyword --output-format json
```
3. Run age-filtered strategy:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy age-filtered-keyword --output-format json
```
4. Run compare mode:
```bash
python3 -m src.main --question "when do babies usually smile?" --age-months 2 --strategy compare --output-format json
```
5. Inspect captured evaluation artifact:
```bash
cat artifacts/sample_eval.json
```

## Requirement-to-Implementation Mapping
The following table maps each core requirement to implementation and evidence used for reviewer verification.

| Requirement | Implementation | Proof |
|---|---|---|
| Local-only execution | No cloud APIs; deterministic local modules | Met by implementation + tests |
| Retrieval mechanism | `KeywordRetriever`, `AgeFilteredKeywordRetriever` | Met by implementation + tests |
| Two strategy comparison | Strategy runner + compare rows + artifact writer | Met by implementation + artifact evidence |
| Answer generation component | `TemplateAnswerGenerator` | Met by implementation + tests |
| Confidence/uncertainty fallback | `FallbackPolicy` with deterministic signals and reasons | Met by implementation + tests |
| Safety/noisy exclusion | Trusted repository pinned to milestones only | Met by implementation + tests |
| Thin orchestration | Thin QA CLI + QA orchestration service | Met by implementation + tests |
| Output formatting | QA text/json formatter | Met by implementation + tests |
| Deterministic repeatability | Stable ranking/scoring and repeatability checks | Met by implementation + tests |

## Future extension: local LLM based summarization
- A local LLM can be added as another generator implementing the same interface.
- Retrieval, safety boundaries, and fallback policy remain deterministic and reusable.
- A/B comparison against deterministic baseline can be done before enabling LLM by default.
