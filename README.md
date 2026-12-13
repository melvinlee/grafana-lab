# grafana-lab

Local lab with Prometheus, Grafana, node-exporter and a sample VM inventory dashboard.

## Start

```sh
docker compose up -d
```

| Service       | URL                    | Notes                         |
|---------------|------------------------|-------------------------------|
| Grafana       | http://localhost:3000  | login `admin` / `admin`       |
| Prometheus    | http://localhost:9090  |                               |
| node-exporter | http://localhost:9100  | scraped by Prometheus         |
| csv-server    | internal only          | serves `./data` to Grafana    |

Grafana starts with these already set up (`grafana/provisioning/`):

- **Prometheus** datasource (the default)
- **Infinity** datasource (installed on first start, needs internet), allowed to read only from `http://csv-server`
- **VM Inventory** dashboard in the *Lab* folder: http://localhost:3000/d/vm-inventory

## VM inventory sample data

`src/generate_vm_inventory.py` writes `data/vm_inventory.csv` with one row per VM: name,
environment, datacenter, cluster, OS, vCPU, memory, disk, power state, owner team, application,
IP, created date, CPU/memory use and monthly cost. The same seed always gives the same data.

```sh
python3 src/generate_vm_inventory.py                     # 250 VMs, seed 42
python3 src/generate_vm_inventory.py --count 1000 --seed 7
```

Reload the dashboard to see the new data; nothing needs restarting. Edits to
`grafana/dashboards/*.json` are picked up within 30 seconds.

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
