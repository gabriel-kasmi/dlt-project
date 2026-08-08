import dlt
from dlt.sources.filesystem import readers


def delete_columns(record):
    for field in ["ttl", "extra_attributes"]:
        record.pop(field, None)
    return record


def fetch_gcs_files(bucket_url, file_glob="**/*.jsonl"):
    return readers(
        bucket_url=bucket_url,
        file_glob=file_glob
    ).read_jsonl()


def load_from_gcs():
    gcs_source = fetch_gcs_files(
        bucket_url="gs://your-bucket-name/path",
        file_glob="**/*.jsonl"
    )
    gcs_source.add_map(delete_columns)

    pipeline = dlt.pipeline(
        pipeline_name="gcs_to_snowflake",
        destination="snowflake",
        dataset_name="gcs_data",
    )

    info = pipeline.run(gcs_source, write_disposition="merge")
    print(info)


if __name__ == "__main__":
    load_from_gcs()
