import dlt
from dlt.sources.sql_database import sql_database


def delete_columns(record):
    for field in ["ttl", "extra_attributes"]:
        record.pop(field, None)
    return record


def load_from_postgres(tables):
    source = sql_database().with_resources(*tables)
    
    source.table_name.add_map(delete_columns)

    source.table_name.apply_hints(
        write_disposition="replace",
        primary_key="user_id",
        incremental=dlt.sources.incremental("updated_at")
    )

    pipeline = dlt.pipeline(
        pipeline_name="postgres_to_bigquery",
        destination="bigquery",
        dataset_name="postgres",
    )

    info = pipeline.run(source, write_disposition="merge")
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
