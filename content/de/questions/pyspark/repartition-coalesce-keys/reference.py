from pyspark.sql import functions as F

def key_partition_report(spark, events):
    keyed = events.repartition(5, "key").coalesce(2)
    return (
        keyed.withColumn("pid", F.spark_partition_id())
        .groupBy("key")
        .agg(F.countDistinct("pid").alias("partition_count"))
    )
