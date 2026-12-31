from pyspark.sql import functions as F

def category_totals(spark, sales):
    completed = sales.filter(F.col("status") == "completed").select("category", "amount")
    return completed.groupBy("category").agg(F.sum("amount").alias("total"))
