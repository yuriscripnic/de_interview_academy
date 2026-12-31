from pyspark.sql import Window
from pyspark.sql import functions as F

def top_per_department(spark, employees, n):
    window = Window.partitionBy("dept").orderBy(
        F.col("salary").desc(), F.col("name").asc()
    )
    ranked = employees.withColumn("rn", F.row_number().over(window))
    return ranked.filter(F.col("rn") <= n).select("dept", "name", "salary")
