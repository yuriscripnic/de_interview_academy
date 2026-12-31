from pyspark.sql import functions as F

def key_partition_spread(spark, events):
    keyed = events.repartition(4, "key")
    return (
        keyed.withColumn("pid", F.spark_partition_id())
        .groupBy("key")
        .agg(F.countDistinct("pid").alias("partition_count"))
    )
