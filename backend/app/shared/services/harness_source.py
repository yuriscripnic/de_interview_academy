"""Harness source executed inside the isolated subprocess."""

HARNESS_SOURCE = r'''
import contextlib
import copy
import importlib.util
import io
import json
import os
import sys
import time
import traceback
import types

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results.jsonl")
MAX_TRACEBACK_CHARS = 8000
MAX_OUTPUT_CHARS = 8000


class CappedBuffer(io.StringIO):
    def __init__(self, limit=MAX_OUTPUT_CHARS):
        super().__init__()
        self.limit = limit
        self.truncated = False

    def write(self, text):
        if not text:
            return 0
        current = self.tell()
        if current >= self.limit:
            self.truncated = True
            return len(text)
        remaining = self.limit - current
        if len(text) > remaining:
            self.truncated = True
            text = text[:remaining]
        return super().write(text)


def finalize_output(buffer):
    text = buffer.getvalue()
    if buffer.truncated:
        text += "\n... (output truncated)"
    return text


def format_traceback(exc, extra_files=()):
    allowed = {"solution.py", *extra_files}
    try:
        te = traceback.TracebackException.from_exception(exc)

        def filter_chain(item):
            frames = [
                frame
                for frame in item.stack
                if os.path.basename(frame.filename) in allowed
            ]
            item.stack = traceback.StackSummary.from_list(frames)
            if item.__cause__ is not None:
                filter_chain(item.__cause__)
            if item.__context__ is not None:
                filter_chain(item.__context__)

        filter_chain(te)
        text = (
            "".join(te.format())
            .replace(HERE + os.sep, "")
            .replace(HERE, "")
        )
    except Exception:
        text = f"{type(exc).__name__}: {exc}"
    if len(text) > MAX_TRACEBACK_CHARS:
        text = text[:MAX_TRACEBACK_CHARS] + "\n... (traceback truncated)"
    return text


def emit(payload):
    with open(RESULTS, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")
        handle.flush()


def load_solution():
    if "playground_support" not in sys.modules:
        support = types.ModuleType("playground_support")

        def emit_event(*args, **kwargs):
            return None

        support.emit_event = emit_event
        sys.modules["playground_support"] = support
    path = os.path.join(HERE, "solution.py")
    spec = importlib.util.spec_from_file_location("solution", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load solution.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["solution"] = module
    spec.loader.exec_module(module)
    return module


def discover(module):
    names = [
        name
        for name, value in vars(module).items()
        if not name.startswith("_")
        and callable(value)
        and getattr(value, "__module__", None) == module.__name__
    ]
    if not names:
        raise RuntimeError("no public function found in solution.py")
    return names[0]


def check(case, result, args):
    if result != case["expected"]:
        return False
    for extra in case.get("check_args_after") or []:
        index = extra["arg_index"]
        if extra["compare"] == "prefix_using_result":
            if not isinstance(result, int) or isinstance(result, bool):
                return False
            if args[index][:result] != extra["expected"]:
                return False
        elif args[index] != extra["expected"]:
            return False
    return True


def run_call_case(case, function):
    args = copy.deepcopy(case["args"])
    started = time.perf_counter()
    payload = {
        "kind": "call",
        "name": case["name"],
        "visible": case["visible"],
        "passed": False,
    }
    stdout = CappedBuffer()
    stderr = CappedBuffer()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            result = function(*args)
            payload["passed"] = check(case, result, args)
            payload["actual"] = result
            payload["expected"] = case["expected"]
        except BaseException as exc:
            payload["error_type"] = type(exc).__name__
            payload["error_message"] = str(exc)[:2000]
            payload["traceback"] = format_traceback(exc)
            payload["expected"] = case["expected"]
    payload["stdout"] = finalize_output(stdout)
    payload["stderr"] = finalize_output(stderr)
    payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
    return payload


def run_ops_case(module, case):
    started = time.perf_counter()
    payload = {
        "kind": "ops",
        "name": case["name"],
        "visible": case["visible"],
        "passed": False,
    }
    results = []
    stdout = CappedBuffer()
    stderr = CappedBuffer()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            ops = copy.deepcopy(case["ops"])
            cls = getattr(module, case["class_name"])
            instance = cls(*ops[0][1:])
            results.append(None)
            for op in ops[1:]:
                method = getattr(instance, op[0])
                results.append(method(*op[1:]))
            payload["actual"] = results
            payload["expected"] = case["expected"]
            payload["passed"] = results == case["expected"]
        except BaseException as exc:
            payload["actual"] = results
            payload["expected"] = case["expected"]
            payload["error_type"] = type(exc).__name__
            payload["error_message"] = str(exc)[:2000]
            payload["traceback"] = format_traceback(exc)
    payload["stdout"] = finalize_output(stdout)
    payload["stderr"] = finalize_output(stderr)
    payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
    return payload


def run_script_case(module, case):
    started = time.perf_counter()
    payload = {
        "kind": "script",
        "name": case["name"],
        "visible": case["visible"],
        "passed": False,
    }
    script_file = case["script_file"]
    stdout = CappedBuffer()
    stderr = CappedBuffer()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            with open(os.path.join(HERE, script_file), encoding="utf-8") as handle:
                source = handle.read()
            scope = {"solution": module, "__name__": "__main__"}
            exec(compile(source, script_file, "exec"), scope)
            payload["passed"] = True
        except AssertionError as exc:
            payload["error_message"] = str(exc)[:2000] or "AssertionError"
            payload["traceback"] = format_traceback(exc, (script_file,))
        except BaseException as exc:
            payload["error_type"] = type(exc).__name__
            payload["error_message"] = str(exc)[:2000]
            payload["traceback"] = format_traceback(exc, (script_file,))
    payload["stdout"] = finalize_output(stdout)
    payload["stderr"] = finalize_output(stderr)
    payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
    return payload


def main():
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as handle:
        cases = json.load(handle)
    stdout = CappedBuffer()
    stderr = CappedBuffer()
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            module = load_solution()
    finally:
        emit(
            {
                "output": {
                    "stdout": finalize_output(stdout),
                    "stderr": finalize_output(stderr),
                }
            }
        )
    function_name = next(
        (
            case.get("function_name")
            for case in cases
            if case.get("kind") == "call" and case.get("function_name")
        ),
        None,
    )
    function = None
    if any(case.get("kind") == "call" for case in cases):
        function = (
            getattr(module, function_name)
            if function_name
            else getattr(module, discover(module))
        )
    for case in cases:
        kind = case.get("kind", "call")
        if kind == "call":
            payload = run_call_case(case, function)
        elif kind == "ops":
            payload = run_ops_case(module, case)
        elif kind == "script":
            payload = run_script_case(module, case)
        else:
            raise RuntimeError(f"unknown case kind: {kind}")
        emit(payload)


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:
        emit(
            {
                "fatal": type(exc).__name__,
                "message": str(exc)[:2000],
                "traceback": format_traceback(exc),
            }
        )
        traceback.print_exc()
        sys.exit(1)
'''
