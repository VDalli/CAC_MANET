from simulation.manet_simulation import as_table_rows, run_experiment


def main() -> None:
    rows = as_table_rows(run_experiment())
    headers = [
        "mobility",
        "nodes",
        "policy",
        "delivery_ratio",
        "avg_delay_hops",
        "overhead",
        "context_relevance",
        "energy_proxy",
    ]
    print(",".join(headers))
    for row in rows:
        print(",".join(str(row[h]) for h in headers))


if __name__ == "__main__":
    main()

