import dlt
from dlt.sources.sql_database import sql_database


def load_from_bigquery(tables):
    bq_source = sql_database("bigquery://my-gcp-project/my_dataset")
    bq_source.with_resources(*tables)

    pipeline = dlt.pipeline(
        pipeline_name="bq_reverse_etl",
        destination="postgres",
        dataset_name="public"
    )

    info = pipeline.run(bq_source, write_disposition="replace")
    print(info)


if __name__ == "__main__":
    tables = [
        "brands",
        "products",
        "sales",
    ]

    load_from_bigquery(tables)
