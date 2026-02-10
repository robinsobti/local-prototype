"""CLI entry point for the deterministic AI system scaffold."""

from __future__ import annotations

import argparse
import sys

from src.domain.models import UserQuestion
from src.evaluation.compare import build_comparison_rows, write_comparison_artifact
from src.evaluation.strategy_runner import StrategyRunner
from src.formatters.qa_formatter import QAFormatter
from src.generators.template_generator import TemplateAnswerGenerator
from src.retrievers.age_filtered_keyword_retriever import AgeFilteredKeywordRetriever
from src.retrievers.keyword_retriever import KeywordRetriever
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.safety.fallback import FallbackPolicy
from src.services.qa_orchestration_service import QAOrchestrationService


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""

    parser = argparse.ArgumentParser(description="Deterministic local QA generator")
    parser.add_argument("--question", required=True, help="Question text for QA mode.")
    parser.add_argument("--age-months", type=int, dest="age_months", help="Optional age in months for QA retrieval.")
    parser.add_argument(
        "--strategy",
        choices=["keyword", "age-filtered-keyword", "compare"],
        default="keyword",
        help="QA strategy selection.",
    )
    parser.add_argument(
        "--output-format",
        choices=["text", "json"],
        default="text",
        help="Output format for final QA response.",
    )
    return parser.parse_args()


def build_qa_service(strategy: str) -> QAOrchestrationService:
    """Construct a QA service for a selected strategy."""
    repository = TrustedContentRepository()
    generator = TemplateAnswerGenerator()
    fallback = FallbackPolicy()
    if strategy == "age-filtered-keyword":
        retriever = AgeFilteredKeywordRetriever(repository)
    else:
        retriever = KeywordRetriever(repository)
    return QAOrchestrationService(
        retriever=retriever,
        generator=generator,
        fallback_policy=fallback,
        strategy_name=strategy,
    )


def run_qa_orchestration(
    question_text: str,
    strategy: str,
    output_format: str,
    age_months: int | None = None,
) -> str:
    """Run QA mode orchestration and return formatted output."""
    formatter = QAFormatter(output_format=output_format)
    question = UserQuestion(text=question_text, age_months=age_months)

    if strategy == "compare":
        runner = StrategyRunner(
            services=[
                build_qa_service("keyword"),
                build_qa_service("age-filtered-keyword"),
            ]
        )
        strategy_results = runner.run([question], top_k=3)
        rows = build_comparison_rows(strategy_results)
        write_comparison_artifact(rows)
        return formatter.format_comparison(rows)

    service = build_qa_service(strategy)
    result = service.answer_question(question, top_k=3)
    return formatter.format_result(result)


def main() -> None:
    """CLI entry point."""

    args = parse_args()
    try:
        output = run_qa_orchestration(
            question_text=args.question,
            strategy=args.strategy,
            output_format=args.output_format,
            age_months=args.age_months,
        )
    except (ValueError, FileNotFoundError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error

    print(output)


if __name__ == "__main__":
    main()
