import dlt
from salesforce import salesforce_source


def load_from_salesforce():
    sales_force_source = salesforce_source()

    pipeline = dlt.pipeline(
        pipeline_name="salesforce_to_bigquery",
        destination="bigquery",
        dataset_name="salesforce",
    )

    info = pipeline.run(sales_force_source, write_disposition="replace")
    print(info)


if __name__ == "__main__":
    load_from_salesforce()
