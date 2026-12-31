from app.de.services import pyspark_runner
from app.de.services.pyspark_runner import PySparkRunner, SparkCaseSpec

SALES_TABLE = {
    "sales": {
        "schema": [["dept", "string"], ["amount", "int"]],
        "rows": [["eng", 10], ["sales", 5], ["eng", 20]],
    }
}

REFERENCE_CODE = (
    "from pyspark.sql import functions as F\n"
    "\n"
    "def dept_totals(spark, sales):\n"
    "    return sales.groupBy('dept').agg(F.sum('amount').alias('total'))\n"
)


def _sales_case(expected, *, visible=True):
    return SparkCaseSpec(
        name="groups",
        visible=visible,
        tables=SALES_TABLE,
        call={"sales": {"table": "sales"}},
        expected=expected,
        function_name="dept_totals",
    )


async def test_reference_function_passes_and_compares_rows_unordered():
    spec = _sales_case([["sales", 5], ["eng", 30]])
    result = await PySparkRunner().run(REFERENCE_CODE, [spec])
    assert result.status == "passed"
    assert result.cases[0].passed is True


async def test_wrong_result_reports_actual_for_visible_case():
    spec = _sales_case([["sales", 99], ["eng", 30]], visible=True)
    result = await PySparkRunner().run(REFERENCE_CODE, [spec])
    assert result.status == "failed"
    case = result.cases[0]
    assert case.passed is False
    assert case.expected == [["sales", 99], ["eng", 30]]
    assert sorted(case.actual) == [["eng", 30], ["sales", 5]]


async def test_scalar_return_compares_value():
    spec = SparkCaseSpec(
        name="count",
        visible=True,
        tables=SALES_TABLE,
        call={"sales": {"table": "sales"}},
        expected=3,
        function_name="row_count",
    )
    code = "def row_count(spark, sales):\n    return sales.count()\n"
    result = await PySparkRunner().run(code, [spec])
    assert result.status == "passed"
    assert result.cases[0].passed is True
    assert result.cases[0].actual == 3


async def test_dates_and_decimals_normalize_to_json_safe():
    tables = {
        "events": {
            "schema": [["day", "string"], ["whole", "string"], ["frac", "string"]],
            "rows": [["2024-01-02", "7.00", "10.50"]],
        }
    }
    spec = SparkCaseSpec(
        name="types",
        visible=True,
        tables=tables,
        call={"events": {"table": "events"}},
        expected=[["2024-01-02", 7, 10.5]],
        function_name="shape",
    )
    code = (
        "from pyspark.sql import functions as F\n"
        "\n"
        "def shape(spark, events):\n"
        "    return events.select(\n"
        "        F.to_date('day').alias('day'),\n"
        "        F.col('whole').cast('decimal(10,2)').alias('whole'),\n"
        "        F.col('frac').cast('decimal(10,2)').alias('frac'),\n"
        "    )\n"
    )
    result = await PySparkRunner().run(code, [spec])
    assert result.status == "passed"
    assert result.cases[0].actual == [["2024-01-02", 7, 10.5]]


async def test_missing_jre_is_actionable_error(monkeypatch):
    monkeypatch.setattr("app.de.services.pyspark_runner.find_java_home", lambda: None)
    spec = _sales_case([["eng", 30], ["sales", 5]])
    result = await PySparkRunner().run(REFERENCE_CODE, [spec])
    assert result.status == "error"
    assert result.cases == []
    assert result.fatal is not None
    assert result.fatal["fatal"] == "JreNotFound"
    assert "make setup-jre" in result.fatal["message"]


def test_find_java_home_falls_back_to_sibling_study_repo(tmp_path, monkeypatch):
    monkeypatch.delenv("JAVA_HOME", raising=False)
    fake_file = tmp_path / "de_academy" / "backend" / "app" / "de" / "services" / "pyspark_runner.py"
    fake_file.parent.mkdir(parents=True)
    fake_file.write_text("")
    sibling_jdk = (
        tmp_path / "study_DE_interviews" / ".tools" / "jdk-17-test"
    )
    (sibling_jdk / "bin").mkdir(parents=True)
    (sibling_jdk / "bin" / "java").write_text("")
    monkeypatch.setattr(pyspark_runner, "__file__", str(fake_file))
    assert pyspark_runner.find_java_home() == sibling_jdk
