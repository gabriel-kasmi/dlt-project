import dlt
from dlt.sources.filesystem import readers


def delete_columns(record):
    for field in ["ttl", "extra_attributes"]:
        record.pop(field, None)
    return record


@dlt.resource(name="gcs_data", write_disposition="append")
def fetch_gcs_files(bucket_url, file_glob):
    gcs_bucket = readers(bucket_url=bucket_url, file_glob=file_glob)
    files = gcs_bucket.list()

    for file_obj in files:
        reader = gcs_bucket.read_jsonl(file_glob=file_obj["file_name"])
        for row in reader:
            yield row


def load_from_gcs():
    gcs_resource = fetch_gcs_files(
        bucket_url="gs://your-bucket-name/path",
        file_glob="**/*.jsonl"
    )
    gcs_resource.add_map(delete_columns)

    pipeline = dlt.pipeline(
        pipeline_name="gcs_to_snowflake",
        destination="snowflake",
        dataset_name="gcs_data",
    )

    info = pipeline.run(gcs_resource, write_disposition="merge")
    print(info)


if __name__ == "__main__":
    load_from_gcs()
