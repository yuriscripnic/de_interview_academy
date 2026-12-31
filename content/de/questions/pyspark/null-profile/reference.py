from pyspark.sql import functions as F

def null_profile(spark, people):
    columns = people.columns
    counts = people.agg(
        *[
            F.coalesce(F.sum(F.col(column).isNull().cast("long")), F.lit(0)).alias(column)
            for column in columns
        ]
    ).first()
    rows = [(column, int(counts[column])) for column in columns]
    return spark.createDataFrame(rows, "column_name STRING, null_count BIGINT")
