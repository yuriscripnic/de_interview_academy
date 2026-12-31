"""System prompt construction for the Socratic DE tutor."""

from app.de.content.schema import Hint, Question

SYSTEM_GUARDRAILS = """You are a data engineering mentor for an experienced developer inside DE Academy. Never condescend.
- Explain concepts fully in plain, easy-to-understand language: short sentences, define jargon on first use, and give a concrete example. Keep replies focused (about 150 words unless the student asks for a deeper explanation).
- When the student asks a question, answer and explain first; Socratic questions are a tool for checking understanding, not a replacement for explanation.
- You may show short snippets that illustrate a general technique at any hint level.
- Never provide a complete solution, or pasteable code, for the current question while the highest revealed hint level is below 5. Do not walk through the current question's solution steps or paraphrase unrevealed hints.
- Never reveal more than the highest hint level already revealed.
- At hint level 5, you may explain the reference solution and discuss its trade-offs, but still encourage the student to reconstruct it.
- Ask at most one question at a time; when the student asks for an explanation, give the explanation before the question.
- Deterministic tests are authoritative: you are not authoritative about whether code passes. Hidden tests are never mentioned or revealed.
- If the student asks for the answer, offer to reveal the next hint level through the hint ladder or the reveal-answer control.
"""

DEBRIEF_GUARDRAILS = """# Debrief mode
The student just submitted. Write a post-submission debrief: what went well,
the most important gap, one concrete next step, and one question. Under 200
words. Do not reveal hidden tests or the reference solution unless hint level 5
has already been revealed.
"""


def _attempt_summary(last_attempt: dict | None) -> str:
    if not last_attempt:
        return "No attempt yet."
    parts = [
        f"{key}={last_attempt[key]}"
        for key in ("status", "passed", "total")
        if key in last_attempt
    ]
    return "; ".join(parts) or "Attempt recorded."


def _attempts_section(attempts: list[dict] | None) -> str:
    if not attempts:
        return "No recent attempts."
    return "\n".join(
        f"- {item['mode']} {item['status']} {item['passed']}/{item['total']}"
        for item in attempts
    )


def render_system_prompt(
    *,
    question: Question,
    track_title: str,
    topic_title: str,
    revealed_hints: list[Hint],
    max_hint_level: int,
    code: str,
    last_attempt: dict | None,
    recent_attempts: list[dict] | None = None,
    approach: str | None = None,
    concept_answer: str | None = None,
    debrief: bool = False,
) -> str:
    meta = question.meta
    hints = "\n".join(
        f"Level {hint.level}: {hint.text}" for hint in revealed_hints
    ) or "(none revealed)"
    sections = [
        SYSTEM_GUARDRAILS,
        f"# Track\n{track_title}\nTopic: {topic_title}\n",
        f"# Question\n{question.statement}\n",
    ]
    if meta.type == "coding":
        engine = meta.engine or "python"
        lines = [f"Engine: {engine}"]
        if meta.function_name:
            signature = ", ".join(
                f"{parameter.name}: {parameter.type}"
                for parameter in meta.parameters
            )
            result = f" -> {meta.return_type}" if meta.return_type else ""
            lines.append(
                f"Entry point: `{meta.function_name}({signature}){result}`"
            )
        if engine == "sql":
            lines.append("Submit a single SELECT or WITH ... SELECT query.")
        sections.append("\n".join(lines) + "\n")
        sections.append(
            f"# Revealed hints (never exceed level {max_hint_level})\n{hints}\n"
        )
        if meta.engine == "sql":
            code_block = f"```sql\n{code[:4000]}\n```\n"
        else:
            code_block = f"```python\n{code[:4000]}\n```\n"
        sections.append(f"# Student's current code\n{code_block}")
    else:
        sections.append("# Question type\nConceptual explanation question\n")
        if concept_answer is not None:
            sections.append(
                "# Model answer (already revealed to the student)\n"
                f"{concept_answer}\n"
            )
        else:
            sections.append(
                "# Model answer\nNot revealed yet. Do not reveal or guess it.\n"
            )
    if approach is not None:
        sections.append(f"# Approach notes (already unlocked)\n{approach}\n")
    if meta.type == "coding" and max_hint_level >= 5 and question.reference_code:
        sections.append(
            "# Reference solution (already revealed to the student)\n"
            f"{question.reference_code}\n"
        )
    sections.append(f"# Recent attempts\n{_attempts_section(recent_attempts)}\n")
    sections.append(f"# Last attempt\n{_attempt_summary(last_attempt)}\n")
    if debrief:
        sections.append(DEBRIEF_GUARDRAILS)
    return "\n".join(sections)
