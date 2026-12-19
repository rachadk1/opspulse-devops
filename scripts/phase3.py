"""Run from the repository root with python -m scripts.phase3."""
import secrets
import subprocess
import sys
from pathlib import Path

from app import create_app

root = Path(__file__).resolve().parents[1]
db = ["docker", "compose", "exec", "-T", "db"]


def run(*args, **kwargs):
    return subprocess.run(args, check=True, cwd=root, **kwargs)


def sql(statement, name="opspulse"):
    result = run(*db, "psql", "-XAtq", "-v", "ON_ERROR_STOP=1", "-U", "postgres",
                 "-d", name, input=statement.encode(), stdout=subprocess.PIPE)
    return result.stdout.decode().strip()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def migrate():
    key = root / ".app-password"
    exists = sql("SELECT 1 FROM pg_roles WHERE rolname='opspulse_app';")
    if not exists and not key.exists():
        with key.open("x") as file:
            file.write(secrets.token_hex(32))
    require(key.exists(), "Restore the original .app-password before continuing")
    password = key.read_text().strip()
    require(len(password) == 64 and all(c in "0123456789abcdef" for c in password),
            "Unexpected local secret format")
    role = "" if exists else f"CREATE ROLE opspulse_app LOGIN PASSWORD '{password}';"
    migration = (root / "scripts/001_tickets.sql").read_text()
    sql("BEGIN; " + role + migration + " COMMIT;")
    require(sql("SELECT NOT (rolsuper OR rolcreatedb OR rolcreaterole) FROM pg_roles "
                "WHERE rolname='opspulse_app';") == "t", "Unexpected role privileges")
    print("OK migration 001 + application role")


def verify():
    first, second = create_app(), create_app()
    a, b = first.test_client(), second.test_client()
    require(a.get("/ready").status_code == 200, "PostgreSQL not ready")
    title = "Persistence probe " + secrets.token_hex(8)
    created = a.post("/api/tickets", json={"title": title})
    require(created.status_code == 201, "Insert failed")
    path = created.location
    try:
        first.extensions["tickets"].engine.dispose()
        require(b.get(path).json["title"] == title, "Persistence check failed")
        require(b.patch(path, json={"status": "Resolved"}).status_code == 200, "Update failed")
        print("OK PostgreSQL persistence across two Flask instances")
    finally:
        require(b.delete(path).status_code == 204, "Probe cleanup failed")
    require(b.get(path).status_code == 404, "Delete failed")


def backup():
    folder = root / "backups"
    folder.mkdir(exist_ok=True)
    temp = "restore_" + secrets.token_hex(6)
    archive = folder / (temp + ".dump")
    with archive.open("xb") as out:
        run(*db, "pg_dump", "-U", "postgres", "-Fc", "opspulse", stdout=out)
    run(*db, "createdb", "-U", "postgres", temp)
    try:
        with archive.open("rb") as data:
            run(*db, "pg_restore", "-U", "postgres", "--exit-on-error", "-d", temp, stdin=data)
        tables = ["tickets", "schema_versions"]
        # The optional persistence exercise is not part of the application schema.
        if sql("SELECT to_regclass('public.lab_persistence') IS NOT NULL;") == "t":
            tables.append("lab_persistence")
        for table in tables:
            query = f"SELECT count(*) FROM public.{table};"
            require(sql(query) == sql(query, temp), "Row count mismatch: " + table)
        print("OK restore and row counts:", archive.name)
    finally:
        run(*db, "dropdb", "-U", "postgres", temp)


if __name__ == "__main__":
    run(sys.executable, "-m", "unittest", "discover", "-s", "tests")
    run("docker", "compose", "up", "-d", "--wait", "db")
    migrate()
    verify()
    backup()
