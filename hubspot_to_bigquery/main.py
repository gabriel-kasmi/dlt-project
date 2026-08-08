import dlt
from hubspot import hubspot


def load_from_hubspot():
    hubspot_source = hubspot()

    pipeline = dlt.pipeline(
        pipeline_name="hubspot_to_bigquery",
        destination="bigquery",
        dataset_name="hubspot"
    )

    info = pipeline.run(hubspot_source, write_disposition="replace")
    print(info)


if __name__ == "__main__":
    load_from_hubspot()
