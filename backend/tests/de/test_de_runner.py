from app.shared.services.runner import (
    CaseSpec,
    LimitSpec,
    OperationCaseSpec,
    PythonRunner,
    ScriptCaseSpec,
    run_isolated,
)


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
