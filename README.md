# dlt Data Pipeline Collection

A collection of independent data pipelines built using [dlt (data load tool)](https://dlthub.com/). Each pipeline is self-contained in its own subdirectory and demonstrates different source-to-destination patterns.

## Pipelines

| Pipeline | Source | Destination | Description |
|---|---|---|---|
| [`api_to_snowflake`](api_to_snowflake/) | Velib REST API | Snowflake | Fetches Paris bike-share station status data |
| [`api_to_snowflake_streaming`](api_to_snowflake_streaming/) | Velib REST API (streaming) | Snowflake | Same as above using manual streaming with `requests` |
| [`gcs_to_snowflake`](gcs_to_snowflake/) | GCS JSONL files | Snowflake | Loads JSONL files from Google Cloud Storage |
| [`gcs_to_snowflake_streaming`](gcs_to_snowflake_streaming/) | GCS JSONL files (iterating) | Snowflake | Same as above using manual file iteration |
| [`postgres_to_bigquery`](postgres_to_bigquery/) | PostgreSQL | BigQuery | Loads tables from PostgreSQL (e.g., Supabase) |
| [`hubspot_to_bigquery`](hubspot_to_bigquery/) | HubSpot CRM API | BigQuery | Loads contacts, deals, tickets, and more from HubSpot |
| [`salesforce_to_bigquery`](salesforce_to_bigquery/) | Salesforce CRM API | BigQuery | Loads opportunities, accounts, leads, and more from Salesforce |

## Prerequisites

- Python 3.9+
- Each pipeline requires its own dependencies (see `requirements.txt` in each directory)

## Quick Start

Each pipeline follows the same pattern:

```bash
cd <pipeline-directory>
pip install -r requirements.txt
python main.py
```

## Configuration

All pipelines use dlt's secrets management via `.dlt/secrets.toml`. Before running any pipeline, configure the required credentials:

### Snowflake Credentials

```toml
[destination.snowflake.credentials]
host = "your-account.snowflakecomputing.com"
username = "your-username"
password = "your-password"
database = "your-database"
warehouse = "your-warehouse"
role = "your-role"
```

### BigQuery Credentials

```toml
[destination.bigquery]
location = "US"

[destination.bigquery.credentials]
project_id = "your-gcp-project"
client_email = "your-service-account@your-project.iam.gserviceaccount.com"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
```

### GCS Credentials

```toml
[sources.filesystem.credentials]
project_id = "your-gcp-project"
client_email = "your-service-account@your-project.iam.gserviceaccount.com"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
```

### PostgreSQL Credentials

```toml
[sources.sql_database.credentials]
drivername = "postgresql"
host = "your-host"
port = 5432
username = "your-username"
password = "your-password"
database = "your-database"
```

### HubSpot Credentials

```toml
[sources.hubspot]
api_key = "your-hubspot-private-app-token"
```

### Salesforce Credentials

```toml
[sources.salesforce]
user_name = "your-salesforce-username"
password = "your-salesforce-password"
security_token = "your-salesforce-security-token"
```

### Velib API Token

```toml
[sources.api]
token = "your-velib-api-bearer-token"
```

## Pipeline Details

### api_to_snowflake / api_to_snowflake_streaming

Fetches bike station data from the [Velib Metropole](https://www.velib-metropole.fr/) open data API.

- **Resources**: `stations` (replace), `bikes` (append)
- **Difference**: The `_streaming` version uses raw `requests` with `stream=True` instead of dlt's `rest_api_source`

### gcs_to_snowflake / gcs_to_snowflake_streaming

Loads JSONL files from a Google Cloud Storage bucket.

- **Write disposition**: merge
- **Note**: Update the `bucket_url` in `main.py` to your GCS bucket path
- **Difference**: The `_streaming` version uses manual file iteration via `source.list()`

### postgres_to_bigquery

Loads tables from a PostgreSQL database into BigQuery using dlt's `sql_database` source.

- **Tables loaded**: `alarm`, `company`, `construction`, `contact`, `delivery_point`, `development`
- **Incremental loading**: Uses `updated_at` as the incremental cursor with `user_id` as primary key

### hubspot_to_bigquery

Loads HubSpot CRM data using a custom verified source.

- **Resources**: contacts, companies, deals, tickets, products, quotes, owners, pipelines, stages, and properties
- **Optional**: Set `include_history=True` to load property history tables
- **Optional**: Set `soft_delete=True` to handle archived records

### salesforce_to_bigquery

Loads Salesforce CRM data using a custom verified source with Bulk API support.

- **Replace mode**: users, roles, contacts, leads, campaigns, products, pricebooks
- **Merge mode**: opportunities, accounts, campaign members, tasks, events (incremental via `SystemModstamp`/`LastModifiedDate`)
- **Authentication**: Supports 6 auth methods (Security Token, Organization ID, Instance, Consumer Key/Secret, JWT, Client Credentials)
- **Production mode**: Set `IS_PRODUCTION = False` in `salesforce/settings.py` to limit queries to 100 records for testing

## Common Patterns

- All pipelines include a `delete_columns` function that removes `ttl` and `extra_attributes` fields
- All pipelines use `.dlt/secrets.toml` for credential management (no `.env` files)
- All pipelines require `dlt>=0.5.1`
