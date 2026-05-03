import dlt
from salesforce import salesforce_source


def load_from_salesforce():
    source = salesforce_source()

    pipeline = dlt.pipeline(
        pipeline_name="salesforce_to_bigquery",
        destination="bigquery",
        dataset_name="salesforce",
    )

    info = pipeline.run(source, write_disposition="replace")
    print(info)


if __name__ == "__main__":
    load_from_salesforce()
