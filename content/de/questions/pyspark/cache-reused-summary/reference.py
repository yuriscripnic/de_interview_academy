from pyspark.sql import functions as F

def customer_summary(spark, orders):
    completed = orders.filter(F.col("status") == "completed").cache()
    counts = completed.groupBy("customer_id").agg(F.count("*").alias("order_count"))
    totals = completed.groupBy("customer_id").agg(F.sum("amount").alias("total"))
    summary = counts.join(totals, "customer_id")
    completed.unpersist()
    return summary
