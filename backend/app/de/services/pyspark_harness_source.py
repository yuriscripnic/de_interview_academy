"""PySpark harness source executed inside the isolated subprocess."""

PYSPARK_HARNESS_SOURCE = r'''
import datetime
import decimal
import importlib.util
import json
import math
import os
import sys
import time
import traceback
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results.jsonl")
MAX_TRACEBACK_CHARS = 8000


def emit(payload):
    with open(RESULTS, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")
        handle.flush()


def format_traceback(exc):
    allowed = {"solution.py"}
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
        text = "".join(te.format()).replace(HERE + os.sep, "").replace(HERE, "")
    except Exception:
        text = f"{type(exc).__name__}: {exc}"
    if len(text) > MAX_TRACEBACK_CHARS:
        text = text[:MAX_TRACEBACK_CHARS] + "\n... (traceback truncated)"
    return text


def normalize(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return str(value)
        if value.is_integer():
            return int(value)
        return value
    if isinstance(value, decimal.Decimal):
        if value.is_nan() or value.is_infinite():
            return str(value)
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [normalize(item) for item in value]
    if isinstance(value, dict):
        return {str(key): normalize(item) for key, item in value.items()}
    return str(value)


def normalize_rows(rows):
    return [[normalize(cell) for cell in row] for row in rows]


def rows_equal(actual, expected, order_matters):
    if order_matters:
        return actual == expected
    actual_keys = Counter(json.dumps(row, sort_keys=True) for row in actual)
    expected_keys = Counter(json.dumps(row, sort_keys=True) for row in expected)
    return actual_keys == expected_keys


def load_solution():
    path = os.path.join(HERE, "solution.py")
    spec = importlib.util.spec_from_file_location("solution", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load solution.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["solution"] = module
    spec.loader.exec_module(module)
    return module


def coerce_value(value, ddl_type):
    if value is None:
        return None
    upper = ddl_type.strip().upper()
    if upper.startswith("DECIMAL") and not isinstance(value, decimal.Decimal):
        return decimal.Decimal(str(value))
    if upper == "DATE" and isinstance(value, str):
        return datetime.date.fromisoformat(value)
    if upper.startswith("TIMESTAMP") and isinstance(value, str):
        return datetime.datetime.fromisoformat(value)
    return value


def build_table(spark, table):
    schema = table["schema"]
    schema_str = ", ".join(f"`{name}` {ddl_type}" for name, ddl_type in schema)
    rows = [
        tuple(
            coerce_value(value, schema[index][1])
            for index, value in enumerate(row)
        )
        for row in table["rows"]
    ]
    return spark.createDataFrame(rows, schema=schema_str)


def build_session():
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[1]")
        .appName("de-academy")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.driver.memory", "1g")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.warehouse.dir", os.path.join(HERE, "warehouse"))
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def run_case(spark, module, case):
    started = time.perf_counter()
    payload = {
        "name": case["name"],
        "visible": case["visible"],
        "passed": False,
    }
    try:
        fn = getattr(module, case["function_name"])
        tables = case["tables"]
        kwargs = {}
        for param, arg in case["call"].items():
            if "table" in arg:
                kwargs[param] = build_table(spark, tables[arg["table"]])
            else:
                kwargs[param] = arg["value"]
        result = fn(spark, **kwargs)
        from pyspark.sql import DataFrame

        if isinstance(result, DataFrame):
            actual = normalize_rows([list(row) for row in result.collect()])
            expected = normalize_rows(case["expected"])
            payload["actual"] = actual
            payload["expected"] = expected
            payload["passed"] = rows_equal(
                actual, expected, bool(case.get("order_matters", False))
            )
        else:
            actual = normalize(result)
            expected = normalize(case["expected"])
            payload["actual"] = actual
            payload["expected"] = expected
            payload["passed"] = actual == expected
    except BaseException as exc:
        payload["error_type"] = type(exc).__name__
        payload["error_message"] = str(exc)[:2000]
        payload["traceback"] = format_traceback(exc)
        try:
            payload["expected"] = normalize(case["expected"])
        except Exception:
            payload["expected"] = case.get("expected")
    payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
    return payload


def main():
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as handle:
        cases = json.load(handle)
    module = load_solution()
    spark = None
    try:
        spark = build_session()
        for case in cases:
            emit(run_case(spark, module, case))
    finally:
        if spark is not None:
            try:
                spark.stop()
            except Exception:
                pass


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
        raise SystemExit(1)
'''
