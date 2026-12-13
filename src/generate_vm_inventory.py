#!/usr/bin/env python3
"""Generate sample VM inventory data as CSV.

Usage: python3 src/generate_vm_inventory.py [--count N] [--seed S] [--out PATH]
The same seed always gives the same data.
"""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ENVIRONMENTS = [("prod", 0.45), ("staging", 0.2), ("dev", 0.25), ("test", 0.1)]
DATACENTERS = {
    "sg-dc1": ["sg1-cl01", "sg1-cl02", "sg1-cl03"],
    "sg-dc2": ["sg2-cl01", "sg2-cl02"],
    "us-east": ["use-cl01", "use-cl02"],
    "eu-west": ["euw-cl01"],
}
OPERATING_SYSTEMS = [
    ("Ubuntu", "22.04", 0.3), ("Ubuntu", "24.04", 0.2), ("RHEL", "8.10", 0.12),
    ("RHEL", "9.4", 0.13), ("Windows Server", "2019", 0.1),
    ("Windows Server", "2022", 0.1), ("Debian", "12", 0.05),
]
TEAMS = {
    "payments": ["payment-api", "ledger", "fraud-check"],
    "platform": ["k8s-node", "gitlab-runner", "vault", "consul"],
    "data": ["kafka", "spark-worker", "postgres", "clickhouse"],
    "web": ["frontend", "cms", "nginx-edge"],
    "identity": ["keycloak", "ldap"],
    "observability": ["prometheus", "loki", "grafana"],
}
SIZES = [  # (vcpu, memory_gb, weight)
    (2, 4, 0.25), (2, 8, 0.2), (4, 16, 0.25), (8, 32, 0.15), (16, 64, 0.1), (32, 128, 0.05),
]
DISK_SIZES = [50, 100, 200, 500, 1000]
POWER_STATES = [("poweredOn", 0.85), ("poweredOff", 0.12), ("suspended", 0.03)]

FIELDS = [
    "vm_name", "environment", "datacenter", "cluster", "os", "os_version",
    "vcpu", "memory_gb", "disk_gb", "power_state", "owner_team", "application",
    "ip_address", "created_date", "cpu_util_pct", "mem_util_pct", "monthly_cost_usd",
]


def pick(rng, weighted):
    return rng.choices(weighted, weights=[w[-1] for w in weighted])[0]


def generate(count, seed):
    rng = random.Random(seed)
    today = date(2026, 12, 1)
    rows, counters = [], {}
    dc_names = list(DATACENTERS)
    for _ in range(count):
        env = pick(rng, ENVIRONMENTS)[0]
        dc = rng.choices(dc_names, weights=[0.35, 0.25, 0.25, 0.15])[0]
        os_name, os_ver, _w = pick(rng, OPERATING_SYSTEMS)
        vcpu, mem, _w = pick(rng, SIZES)
        if env in ("dev", "test"):  # smaller VMs outside prod
            vcpu, mem = max(2, vcpu // 2), max(4, mem // 2)
        team = rng.choice(list(TEAMS))
        app = rng.choice(TEAMS[team])
        power = pick(rng, POWER_STATES)[0]
        key = (env, app)
        counters[key] = counters.get(key, 0) + 1
        name = f"{env[:3]}-{app}-{counters[key]:02d}"
        if power == "poweredOn":
            cpu = round(min(99.0, rng.betavariate(2, 4) * 100), 1)
            memu = round(min(99.0, rng.betavariate(3, 3) * 100), 1)
        else:
            cpu = memu = 0.0
        disk = rng.choice(DISK_SIZES)
        cost = vcpu * 18 + mem * 4 + disk * 0.1
        if env == "prod":
            cost *= 1.25  # HA / backup premium
        if power != "poweredOn":
            cost = disk * 0.1  # storage only
        octet3 = {"prod": 10, "staging": 20, "dev": 30, "test": 40}[env]
        rows.append({
            "vm_name": name,
            "environment": env,
            "datacenter": dc,
            "cluster": rng.choice(DATACENTERS[dc]),
            "os": os_name,
            "os_version": os_ver,
            "vcpu": vcpu,
            "memory_gb": mem,
            "disk_gb": disk,
            "power_state": power,
            "owner_team": team,
            "application": app,
            "ip_address": f"10.{dc_names.index(dc) + 1}.{octet3}.{rng.randint(2, 254)}",
            "created_date": (today - timedelta(days=rng.randint(1, 1500))).isoformat(),
            "cpu_util_pct": cpu,
            "mem_util_pct": memu,
            "monthly_cost_usd": round(cost, 2),
        })
    rows.sort(key=lambda r: r["vm_name"])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=250)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path,
                        default=Path(__file__).resolve().parent.parent / "data" / "vm_inventory.csv")
    args = parser.parse_args()
    rows = generate(args.count, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} VMs to {args.out}")


if __name__ == "__main__":
    main()
