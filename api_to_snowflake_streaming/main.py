import dlt
import requests
import json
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


@dlt.resource(name="stations", write_disposition="replace")
def fetch_stations():
    today = datetime.date.today().isoformat()
    url = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json"
    headers = {
        "X-Center-Key": "my-key",
        "Authorization": f"Bearer {dlt.secrets['sources.api.token']}",
    }
    params = {
        "region": "eu",
        "date": today,
    }

    response = requests.get(url, headers=headers, params=params, stream=True)
    response.raise_for_status()

    for line in response.iter_lines():
        if line:
            record = json.loads(line.decode("utf-8"))
            if record["id"] < 10:
                record = delete_columns(record)
                record = create_columns(record)
                yield record


@dlt.resource(name="bikes", write_disposition="append")
def fetch_bikes():
    today = datetime.date.today().isoformat()
    url = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/bikes_status"
    headers = {
        "X-Center-Key": "my-key",
        "Authorization": f"Bearer {dlt.secrets['sources.api.token']}",
    }
    json_body = {
        "region": "eu",
        "date": today,
    }

    response = requests.post(url, headers=headers, json=json_body, stream=True)
    response.raise_for_status()

    for line in response.iter_lines():
        if line:
            yield json.loads(line.decode("utf-8"))


def load_from_api():
    velib_stations_resource = fetch_stations()
    velib_bikes_resource = fetch_bikes()

    pipeline = dlt.pipeline(
        pipeline_name="api_to_snowflake",
        destination="snowflake",
        dataset_name="api",
    )

    info = pipeline.run([velib_stations_resource, velib_bikes_resource], write_disposition="append")
    print(info)


if __name__ == '__main__':
    load_from_api()
