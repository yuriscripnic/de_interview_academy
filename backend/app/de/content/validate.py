"""Validate every reference solution through the production runners."""

import asyncio
import sys

from app.config import Settings
from app.de.content.registry import ContentError, load_content
from app.de.services.grading import run_question


def main() -> None:
    settings = Settings()
    try:
        bundle = load_content(settings.de_content_dir)
    except ContentError as exc:
        print(f"content error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    coding = [
        question
        for question in bundle.questions.values()
        if question.meta.type == "coding"
    ]

    async def run_all() -> list[str]:
        failures: list[str] = []
        for question in coding:
            result = await run_question(
                question,
                question.reference_code or "",
                settings,
                visible_only=False,
            )
            if result.status != "passed":
                failures.append(question.meta.slug)
                print(f"FAIL {question.meta.slug}: {result.status}", file=sys.stderr)
        return failures

    failures = asyncio.run(run_all())
    if failures:
        raise SystemExit(1)
    print(f"validated {len(coding)} reference solutions")


if __name__ == "__main__":
    main()
