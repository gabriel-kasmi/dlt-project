import dlt
from dlt.sources.rest_api import rest_api_source
from dlt.sources.helpers.rest_client.paginators import SinglePagePaginator
import datetime


def delete_columns(record):
    for field in ["ttl", "extra_attributes"]:
        record.pop(field, None)
    return record


def create_columns(record):
    available_bikes = record["num_bikes_available_types"]
    num_mechanical_bikes = 0
    num_electrical_bikes = 0
    for element in available_bikes:
        mechanical_bikes = element.get("mechanical", None)
        if mechanical_bikes:
            num_mechanical_bikes = mechanical_bikes
        electrical_bikes = element.get("ebike", None)
        if electrical_bikes:
            num_electrical_bikes = electrical_bikes
    record["num_mechanical_bikes"] = num_mechanical_bikes
    record["num_electrical_bikes"] = num_electrical_bikes
    record["insert_time"] = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    return record


def load_from_api():
    api_token = dlt.secrets["sources.api.token"]
    today = datetime.date.today().isoformat()
    velib_source = rest_api_source({
        "client": {
            "base_url": "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/",
            "paginator": SinglePagePaginator(),
            "auth": {
                "type": "bearer",
                "token": api_token,
            },
        },
        "resources": [
            {
                "name": "stations",
                "endpoint": {
                    "path": "station_status.json",
                    "method": "GET",
                },
                "processing_steps": [
                    {"map": delete_columns},
                    {"map": create_columns}
                ]
            },
            {
                "name": "bikes",
                "endpoint": {
                    "path": "bikes_status",
                    "method": "POST",
                    "json": {"date": today},
                }
            }
        ]
    })

    pipeline = dlt.pipeline(
        pipeline_name="api_to_snowflake",
        destination="snowflake",
        dataset_name="velib",
    )

    info = pipeline.run(velib_source, write_disposition="append")
    print(info)


if __name__ == '__main__':
    load_from_api()
