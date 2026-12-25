import duckdb, re

def build():
    c = duckdb.connect()
    for name, f in [("raw_orders","orders"),("stores","stores"),("rider_cost","cost_rider_by_hour"),("experiment","experiment_assignment")]:
        opt = ", types={'created_at':'VARCHAR'}" if f == "orders" else ""
        c.execute(f"CREATE TABLE {name} AS SELECT * FROM read_csv_auto('{f}.csv{".gz" if f=="orders" else ""}'{opt})")
    c.execute(open("01_clean.sql").read())
    return c

if __name__ == "__main__":
    c = build()
    for block in re.split(r"(?m)^(?=-- Q)", open("02_questions.sql").read()):
        if block.strip():
            print(block.splitlines()[0])
            print(c.execute(block).df().to_string(index=False), "\n")
