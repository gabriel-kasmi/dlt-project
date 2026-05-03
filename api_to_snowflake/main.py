import dlt
from dlt.sources.rest_api import rest_api_source
from dlt.sources.helpers.rest_client.paginators import SinglePagePaginator
from dlt.sources.helpers.rest_client.auth import BearerTokenAuth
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
    today = datetime.date.today().isoformat()
    source = rest_api_source({
        "client": {
            "base_url": "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/",
            "paginator": SinglePagePaginator(),
            "auth": BearerTokenAuth(dlt.secrets["sources.api.token"]),
            "headers": {
                "X-Center-Key": "my-key"
            },
        },
        "resources": [
            {
                "name": "stations",
                "endpoint": {
                    "path": "station_status.json",
                    "method": "GET",
                    "params": {
                        "region": "eu",
                        "date": today,
                    },
                },
                "processing_steps": [
                    {"filter": lambda row: row["id"] < 10},
                    {"map": delete_columns},
                    {"map": create_columns},
                ],
                "write_disposition": "replace",
            },
            {
                "name": "bikes",
                "endpoint": {
                    "path": "bikes_status",
                    "method": "POST",
                    "json": {
                        "region": "eu",
                        "date": today,
                    },
                },
            }
        ]
    })

    pipeline = dlt.pipeline(
        pipeline_name="api_to_snowflake",
        destination="snowflake",
        dataset_name="api",
    )

    info = pipeline.run(source, write_disposition="append")
    print(info)


if __name__ == '__main__':
    load_from_api()
