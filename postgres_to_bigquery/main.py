import dlt
from dlt.sources.sql_database import sql_database


def load_from_postgres(tables):
    postgres_source = sql_database().with_resources(*tables)

    pipeline = dlt.pipeline(
        pipeline_name="postgres_to_bigquery",
        destination="bigquery",
        dataset_name="postgres",
    )

    info = pipeline.run(postgres_source, write_disposition="merge")
    print(info)


if __name__ == "__main__":
    tables = [
        "alarm",
        "company",
        "construction",
        "contact",
        "delivery_point",
        "development",
    ]

    load_from_postgres(tables)
