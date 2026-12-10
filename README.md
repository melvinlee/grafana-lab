# grafana-lab

Local lab with Prometheus, Grafana and node-exporter.

## Start

```sh
docker compose up -d
```

| Service       | URL                    | Notes                         |
|---------------|------------------------|-------------------------------|
| Grafana       | http://localhost:3000  | login `admin` / `admin`       |
| Prometheus    | http://localhost:9090  |                               |
| node-exporter | http://localhost:9100  | scraped by Prometheus         |

Grafana starts with a Prometheus datasource already set up (`grafana/provisioning/datasources/`).

## Settings

Set these in your shell or in a `.env` file:

- `GRAFANA_PORT`: host port for Grafana (default `3000`)
- `GF_ADMIN_USER` / `GF_ADMIN_PASSWORD`: Grafana admin login (default `admin` / `admin`)

To add scrape targets, edit `prometheus/prometheus.yml` and reload Prometheus:

```sh
curl -X POST http://localhost:9090/-/reload
```

## Stop

```sh
docker compose down      # keep data
docker compose down -v   # also delete data volumes
```
