import tempfile
from pathlib import Path

import pytest

from app.shared.services.runner import (
    ArgCheckSpec,
    CaseSpec,
    LimitSpec,
    OperationCaseSpec,
    PythonRunner,
    ScriptCaseSpec,
    SubprocessRunner,
    run_isolated,
)


@pytest.mark.asyncio
async def test_passing_submission():
    result = await SubprocessRunner().run(
        "def add(a, b):\n    return a + b\n", [CaseSpec("one", [1, 2], 3, True)]
    )
    assert result.status == "passed"
    assert result.cases[0].passed is True


@pytest.mark.asyncio
async def test_error_and_wrong_answer_are_distinct():
    error = await SubprocessRunner().run(
        "def f():\n    raise RuntimeError('boom')\n", [CaseSpec("boom", [], None, True)]
    )
    assert error.status == "error"
    wrong = await SubprocessRunner().run(
        "def f():\n    return 1\n", [CaseSpec("x", [], 2, True)]
    )
    assert wrong.status == "failed"


@pytest.mark.asyncio
async def test_timeout_kills_and_keeps_partial_results():
    code = "def f(n):\n    if n == 0:\n        return 1\n    while True:\n        pass\n"
    result = await SubprocessRunner().run(
        code,
        [CaseSpec("ok", [0], 1, True), CaseSpec("loop", [1], None, True)],
        timeout_s=0.5,
    )
    assert result.status == "timeout"
    assert result.duration_ms < 3000
    assert result.cases[0].passed is True


@pytest.mark.asyncio
async def test_prefix_check_accepts_arbitrary_tail():
    code = (
        "def dedupe(a):\n"
        "    write = 1\n"
        "    for read in range(1, len(a)):\n"
        "        if a[read] != a[write - 1]:\n"
        "            a[write] = a[read]\n"
        "            write += 1\n"
        "    return write\n"
    )
    case = CaseSpec(
        "dup",
        [[1, 1, 2, 3, 3]],
        3,
        True,
        (ArgCheckSpec(0, "prefix_using_result", [1, 2, 3]),),
    )
    result = await SubprocessRunner().run(code, [case])
    assert result.status == "passed"


@pytest.mark.asyncio
async def test_output_flood_is_capped():
    result = await SubprocessRunner().run("print('x' * 1_000_000)\n", [])
    assert len(result.stdout.encode()) <= 16 * 1024


@pytest.mark.asyncio
async def test_large_allocation_is_contained():
    code = (
        "def f():\n"
        "    data = bytearray(1024 * 1024 * 1024)\n"
        "    return 1\n"
    )
    result = await SubprocessRunner().run(
        code, [CaseSpec("big", [], 1, True)], timeout_s=3
    )
    assert result.status == "error"


@pytest.mark.asyncio
async def test_temp_directory_is_cleaned(monkeypatch):
    created: list[str] = []
    real_mkdtemp = tempfile.mkdtemp

    def tracking_mkdtemp(prefix: str | None = None) -> str:
        path = real_mkdtemp(prefix=prefix)
        created.append(path)
        return path

    monkeypatch.setattr(tempfile, "mkdtemp", tracking_mkdtemp)
    await SubprocessRunner().run(
        "def f():\n    return 1\n", [CaseSpec("x", [], 1, True)]
    )
    assert created and not Path(created[0]).exists()


@pytest.mark.asyncio
async def test_solution_can_import_playground_support():
    code = (
        "from playground_support import emit_event\n"
        "def double(n):\n"
        "    emit_event('noop', ids=[n])\n"
        "    return n * 2\n"
    )
    result = await SubprocessRunner().run(
        code, [CaseSpec(name="two", args=[2], expected=4, visible=True)]
    )
    assert result.status == "passed"


@pytest.mark.asyncio
async def test_import_error_is_reported_as_fatal():
    result = await SubprocessRunner().run(
        "import definitely_missing_module\n\ndef f():\n    return 1\n",
        [CaseSpec("x", [], 1, True)],
    )
    assert result.status == "error"
    assert result.fatal is not None
    assert result.fatal["fatal"] == "ModuleNotFoundError"
    assert "definitely_missing_module" in result.fatal["message"]


@pytest.mark.asyncio
async def test_runtime_error_includes_sanitized_traceback():
    code = "def f(x):\n    return 10 / x\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("zero", [0], None, True)]
    )
    tb = result.cases[0].traceback
    assert tb is not None
    assert "ZeroDivisionError" in tb
    assert 'File "solution.py", line 2' in tb
    assert "harness.py" not in tb
    assert "/tmp/" not in tb


@pytest.mark.asyncio
async def test_syntax_error_fatal_includes_traceback():
    result = await SubprocessRunner().run(
        "def f(:\n    return 1\n", [CaseSpec("x", [], 1, True)]
    )
    assert result.status == "error"
    assert result.fatal is not None
    tb = result.fatal["traceback"]
    assert "SyntaxError" in tb
    assert "solution.py" in tb
    assert "harness.py" not in tb
    assert "/tmp/" not in tb


@pytest.mark.asyncio
async def test_deep_recursion_traceback_is_bounded():
    code = "def f(n):\n    return f(n + 1)\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("boom", [0], None, True)]
    )
    tb = result.cases[0].traceback
    assert tb is not None
    assert "RecursionError" in tb
    assert "solution.py" in tb
    assert len(tb) <= 8000 + len("\n... (traceback truncated)")


@pytest.mark.asyncio
async def test_traceback_is_capped_with_truncation_suffix():
    code = "def f():\n    raise ValueError('x' * 9000)\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("boom", [], None, True)]
    )
    tb = result.cases[0].traceback
    assert tb is not None
    assert tb.endswith("\n... (traceback truncated)")
    assert len(tb) == 8000 + len("\n... (traceback truncated)")


@pytest.mark.asyncio
async def test_print_output_is_captured_per_case():
    code = "def f(x):\n    print('debug', x)\n    return x\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("case", [2], 2, True)]
    )
    assert result.cases[0].stdout.strip() == "debug 2"
    assert result.cases[0].stderr == ""


@pytest.mark.asyncio
async def test_print_output_is_capped():
    code = "def f():\n    print('y' * 100_000)\n    return 1\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("flood", [], 1, True)]
    )
    assert result.cases[0].stdout.startswith("y" * 10)
    assert "output truncated" in result.cases[0].stdout
    assert len(result.cases[0].stdout) <= 8100


@pytest.mark.asyncio
async def test_top_level_print_output_is_captured():
    code = "print('booting')\ndef f():\n    return 1\n"
    result = await SubprocessRunner().run(
        code, [CaseSpec("case", [], 1, True)]
    )
    assert result.stdout.strip() == "booting"
    assert result.cases[0].stdout == ""


async def test_call_case_passes_and_reports_wrong_answer():
    runner = PythonRunner()
    cases = [
        CaseSpec(name="ok", args=[2, 3], expected=5, visible=True, function_name="add"),
        CaseSpec(name="bad", args=[1, 1], expected=3, visible=True, function_name="add"),
    ]
    result = await runner.run("def add(a, b):\n    return a + b\n", cases)
    assert result.status == "failed"
    assert result.cases[0].passed is True
    assert result.cases[1].passed is False
    assert result.cases[1].actual == 2


async def test_operations_case_instantiates_class_and_checks_sequence():
    code = (
        "class LRU:\n"
        "    def __init__(self, cap):\n"
        "        self.cap = cap\n"
        "    def get(self, k):\n"
        "        return 5\n"
    )
    spec = OperationCaseSpec(
        name="ops",
        ops=[["LRU", 2], ["get", 3]],
        expected=[None, 5],
        visible=True,
        class_name="LRU",
    )
    result = await PythonRunner().run(code, [spec])
    assert result.status == "passed"
    assert result.cases[0].passed is True
    assert result.cases[0].actual == [None, 5]


async def test_operations_constructor_error_is_per_case_error_not_fatal():
    code = (
        "class LRU:\n"
        "    def __init__(self, cap):\n"
        "        raise ValueError('bad cap')\n"
    )
    spec = OperationCaseSpec(
        name="ops",
        ops=[["LRU", -1]],
        expected=[None],
        visible=True,
        class_name="LRU",
    )
    result = await PythonRunner().run(code, [spec])
    assert result.status == "error"
    assert result.cases[0].error_type == "ValueError"
    assert result.fatal is None


async def test_script_mode_sees_solution_module_and_import():
    script = (
        "assert solution.VALUE == 4\n"
        "import solution\n"
        "assert solution.VALUE == 4\n"
    )
    spec = ScriptCaseSpec(
        name="visible", script_file="visible_test.py", script_source=script, visible=True
    )
    result = await PythonRunner().run("VALUE = 4\n", [spec])
    assert result.status == "passed"
    assert result.cases[0].passed is True


async def test_script_mode_reports_visible_pass_and_hidden_failure():
    specs = [
        ScriptCaseSpec(
            name="visible",
            script_file="visible_test.py",
            script_source="assert solution.VALUE == 4\n",
            visible=True,
        ),
        ScriptCaseSpec(
            name="hidden",
            script_file="hidden_test.py",
            script_source="assert solution.VALUE == 5\n",
            visible=False,
        ),
    ]
    result = await PythonRunner().run("VALUE = 4\n", specs)
    assert result.status == "failed"
    assert result.cases[0].passed is True
    assert result.cases[1].passed is False
    assert result.cases[1].visible is False


async def test_script_mode_infinite_loop_times_out():
    spec = ScriptCaseSpec(
        name="visible",
        script_file="visible_test.py",
        script_source="while True:\n    pass\n",
        visible=True,
    )
    result = await PythonRunner().run("VALUE = 4\n", [spec], timeout_s=0.5)
    assert result.status == "timeout"


async def test_run_isolated_passes_env_extra_and_custom_limits():
    outcome = await run_isolated(
        {"main.py": "import os\nprint(os.environ.get('FOO'))\n"},
        "main.py",
        timeout_s=5.0,
        env_extra={"FOO": "bar"},
        limits=LimitSpec(cpu_seconds=2, address_space_mb=128, nofile=16, fsize_mb=1),
        temp_prefix="de-test-",
    )
    assert outcome.returncode == 0
    assert outcome.stdout.strip() == "bar"


async def test_python_harness_captures_print_output_per_case_and_caps():
    runner = PythonRunner()
    code = (
        "def add(a, b):\n"
        "    print('debug', a, b)\n"
        "    return a + b\n"
    )
    result = await runner.run(
        code,
        [CaseSpec(name="ok", args=[1, 2], expected=3, visible=True, function_name="add")],
    )
    assert result.status == "passed"
    assert result.cases[0].stdout.strip() == "debug 1 2"
    assert result.cases[0].stderr == ""

    flood = "def add(a, b):\n    print('y' * 100_000)\n    return a + b\n"
    result = await runner.run(
        flood,
        [CaseSpec(name="ok", args=[1, 2], expected=3, visible=True, function_name="add")],
    )
    assert result.cases[0].stdout.startswith("y" * 10)
    assert "output truncated" in result.cases[0].stdout
    assert len(result.cases[0].stdout) <= 8100


async def test_python_harness_captures_top_level_and_script_output():
    runner = PythonRunner()
    result = await runner.run(
        "print('boot')\nVALUE = 4\n",
        [
            ScriptCaseSpec(
                name="visible",
                script_file="visible_test.py",
                script_source="print('script')\nassert solution.VALUE == 4\n",
                visible=True,
            )
        ],
    )
    assert result.status == "passed"
    assert result.stdout.strip() == "boot"
    assert result.cases[0].stdout.strip() == "script"
