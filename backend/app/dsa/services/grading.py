"""Map authored DSA content into runner cases."""

from collections.abc import Sequence

from app.dsa.content.schema import Problem, TestCase
from app.dsa.playground.schema import PlaygroundStage
from app.shared.services.grading import redact_for_client, run_error
from app.shared.services.runner import ArgCheckSpec, CaseSpec


def case_specs_for(
    function_name: str,
    tests: Sequence[TestCase],
    visible_only: bool = False,
) -> list[CaseSpec]:
    return [
        CaseSpec(
            name=case.name,
            args=case.args,
            expected=case.expected,
            visible=case.visible,
            check_args_after=tuple(
                ArgCheckSpec(
                    arg_index=check.arg_index,
                    compare=check.compare,
                    expected=check.expected,
                )
                for check in case.check_args_after
            ),
            function_name=function_name,
        )
        for case in tests
        if case.visible or not visible_only
    ]


def stage_case_specs(
    stage: PlaygroundStage, visible_only: bool = False
) -> list[CaseSpec]:
    return case_specs_for(stage.meta.function_name, stage.tests, visible_only)


def case_specs(problem: Problem, visible_only: bool = False) -> list[CaseSpec]:
    return case_specs_for(problem.meta.function_name, problem.tests, visible_only)


__all__ = [
    "case_specs",
    "case_specs_for",
    "redact_for_client",
    "run_error",
    "stage_case_specs",
]
