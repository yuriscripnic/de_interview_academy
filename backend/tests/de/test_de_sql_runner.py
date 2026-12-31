from app.de.services.sql_runner import SqlCaseSpec, SqlRunner

EMPLOYEES_SCHEMA = (
    "CREATE TABLE employees (dept VARCHAR, name VARCHAR);"
    "INSERT INTO employees VALUES ('eng', 'a'), ('eng', 'b'), ('sales', 'c');"
)


async def test_reference_query_passes_all_cases():
    spec = SqlCaseSpec(
        name="groups",
        schema=EMPLOYEES_SCHEMA,
        expected=[["eng", 2], ["sales", 1]],
        visible=True,
    )
    result = await SqlRunner().run(
        "SELECT dept, count(*) AS n FROM employees GROUP BY dept", [spec]
    )
    assert result.status == "passed"
    assert result.cases[0].passed is True


async def test_wrong_result_reports_actual_and_expected():
    spec = SqlCaseSpec(
        name="groups",
        schema=EMPLOYEES_SCHEMA,
        expected=[["eng", 99], ["sales", 1]],
        visible=True,
    )
    result = await SqlRunner().run(
        "SELECT dept, count(*) AS n FROM employees GROUP BY dept", [spec]
    )
    assert result.status == "failed"
    case = result.cases[0]
    assert case.passed is False
    assert case.expected == [["eng", 99], ["sales", 1]]
    assert sorted(case.actual) == [["eng", 2], ["sales", 1]]


async def test_multiple_statements_rejected():
    spec = SqlCaseSpec(
        name="multi", schema=EMPLOYEES_SCHEMA, expected=[], visible=True
    )
    result = await SqlRunner().run("select 1; drop table employees", [spec])
    assert result.status == "error"
    assert result.cases[0].error_type == "MultipleStatements"


async def test_non_select_rejected():
    spec = SqlCaseSpec(name="ddl", schema=EMPLOYEES_SCHEMA, expected=[], visible=True)
    result = await SqlRunner().run("create table x(i int)", [spec])
    assert result.status == "error"
    assert result.cases[0].error_type == "NoResultSet"


async def test_case_schema_override_runs_in_isolated_database():
    specs = [
        SqlCaseSpec(
            name="one", schema="CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1);",
            expected=[[1]], visible=True,
        ),
        SqlCaseSpec(
            name="two",
            schema="CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2);",
            expected=[[2]], visible=True,
        ),
    ]
    result = await SqlRunner().run("select count(*) from t", specs)
    assert result.status == "passed"
    assert [case.passed for case in result.cases] == [True, True]


async def test_numeric_and_null_normalization():
    spec = SqlCaseSpec(
        name="norm",
        schema="CREATE TABLE t(i INTEGER)",
        expected=[[None, 10]],
        visible=True,
    )
    result = await SqlRunner().run("select null, 10.0::decimal(10,2)", [spec])
    assert result.status == "passed"
    assert result.cases[0].actual == [[None, 10]]


async def test_ordered_and_unordered_comparison():
    schema = "CREATE TABLE t(i INTEGER); INSERT INTO t VALUES (1), (2);"
    unordered = SqlCaseSpec(
        name="unordered", schema=schema, expected=[[2], [1]], visible=True,
        order_matters=False,
    )
    ordered = SqlCaseSpec(
        name="ordered", schema=schema, expected=[[2], [1]], visible=True,
        order_matters=True,
    )
    ok = await SqlRunner().run("select i from t order by i", [unordered])
    assert ok.status == "passed"
    bad = await SqlRunner().run("select i from t order by i", [ordered])
    assert bad.status == "failed"


async def test_recursive_cte_times_out():
    spec = SqlCaseSpec(
        name="inf", schema="CREATE TABLE t(i INTEGER)", expected=[[0]], visible=True
    )
    query = (
        "WITH RECURSIVE t(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM t) "
        "SELECT sum(x) FROM t"
    )
    result = await SqlRunner().run(query, [spec], timeout_s=0.5)
    assert result.status == "timeout"
