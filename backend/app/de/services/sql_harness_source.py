"""DuckDB harness source executed inside the isolated subprocess."""

SQL_HARNESS_SOURCE = r'''
import datetime
import decimal
import json
import math
import os
import time
import traceback
from collections import Counter

import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results.jsonl")
MAX_TRACEBACK_CHARS = 8000


def emit(payload):
    with open(RESULTS, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")
        handle.flush()


def format_traceback(exc):
    text = traceback.format_exc()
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


def run_case(conn, sql, case):
    started = time.perf_counter()
    payload = {
        "name": case["name"],
        "visible": case["visible"],
        "passed": False,
    }
    expected = normalize_rows(case["expected"])
    try:
        statements = duckdb.extract_statements(sql)
    except BaseException as exc:
        payload["error_type"] = type(exc).__name__
        payload["error_message"] = str(exc)[:2000]
        payload["traceback"] = format_traceback(exc)
        payload["expected"] = expected
        payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
        return payload
    if len(statements) != 1:
        payload["error_type"] = "MultipleStatements"
        payload["error_message"] = "Submit exactly one SQL statement."
        payload["expected"] = expected
        payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
        return payload
    if statements[0].type != duckdb.StatementType.SELECT:
        payload["error_type"] = "NoResultSet"
        payload["error_message"] = "Submission must be a SELECT that returns rows."
        payload["expected"] = expected
        payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
        return payload
    try:
        connection = duckdb.connect(":memory:", config={"memory_limit": "1024MB"})
        try:
            connection.execute(case["schema"])
            cursor = connection.execute(sql)
            if cursor.description is None:
                payload["error_type"] = "NoResultSet"
                payload["error_message"] = "Submission must be a SELECT that returns rows."
                payload["expected"] = expected
            else:
                actual = normalize_rows(cursor.fetchall())
                payload["actual"] = actual
                payload["expected"] = expected
                payload["passed"] = rows_equal(
                    actual, expected, bool(case.get("order_matters", False))
                )
        finally:
            connection.close()
    except BaseException as exc:
        payload["error_type"] = type(exc).__name__
        payload["error_message"] = str(exc)[:2000]
        payload["traceback"] = format_traceback(exc)
        payload["expected"] = expected
    payload["duration_ms"] = int((time.perf_counter() - started) * 1000)
    return payload


def main():
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as handle:
        cases = json.load(handle)
    with open(os.path.join(HERE, "solution.sql"), encoding="utf-8") as handle:
        sql = handle.read()
    for case in cases:
        emit(run_case(None, sql, case))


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
