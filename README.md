# OpsPulse — End-to-End DevOps Platform

## Overview

OpsPulse is a hands-on DevOps project designed to demonstrate
the complete software delivery lifecycle, from local development
to production deployment and monitoring.

The project uses an IT ticket management application as a
practical use case for implementing modern DevOps practices.

## Project Objectives

- Develop a Python-based web application.
- Containerize the application using Docker.
- Implement automated testing.
- Build CI/CD pipelines using GitHub Actions.
- Provision AWS infrastructure using Terraform.
- Automate server configuration using Ansible.
- Deploy workloads using Kubernetes.
- Implement monitoring with Prometheus and Grafana.
- Practice incident response and deployment rollback.

## Planned Technology Stack

| Category | Technologies |
|----------|-------------|
| Application | Python, Flask, SQLAlchemy |
| Database | PostgreSQL, Psycopg |
| Version Control | Git, GitHub |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Cloud Provider | AWS |
| Infrastructure as Code | Terraform |
| Configuration Management | Ansible |
| Orchestration | Kubernetes, Helm |
| Monitoring | Prometheus, Grafana |
| Security | Trivy |
| Scripting | Bash |

## Environments

| Environment | Purpose |
|-------------|---------|
| DEV | Development and integration |
| TEST | Testing and release validation |
| PROD | Production-like deployment |

## Project Roadmap

- [x] Local development environment setup
- [x] Git and GitHub workflow
- [x] Application development
- [x] Database integration and automated testing
- [ ] Docker containerization
- [ ] Continuous integration
- [ ] Local Kubernetes deployment
- [ ] AWS infrastructure provisioning
- [ ] Configuration management
- [ ] Cloud Kubernetes deployment
- [ ] Continuous delivery
- [ ] Monitoring and observability
- [ ] Security and rollback testing
- [ ] Final documentation

## Local Development

Prerequisites: Python 3.14, Docker Desktop (or Docker Engine with Compose),
and port 5432 available on the local machine. Run the commands below from the
repository root in Git Bash on Windows.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

On Linux, activate the virtual environment with `source .venv/bin/activate`.
For a new installation, generate the local PostgreSQL administrator password
once. The following command will fail safely if the file already exists.

```bash
python -c "import secrets; open('.env', 'x').write('POSTGRES_PASSWORD=' + secrets.token_hex(24) + '\n')"
python -m scripts.phase3
python run.py
```

The phase 3 script starts PostgreSQL, applies the versioned migration, provisions
a restricted application role, validates persistence and runs a backup/restore
exercise. It creates the local application credential in `.app-password`.
Keep both credential files private and preserve them alongside the existing
database volume. The administrator password in `.env` is used at database
initialization; editing it later does not rotate the existing PostgreSQL password.

| Endpoint | Purpose |
| -------- | ------- |
| `http://127.0.0.1:5000/dashboard` | Incident management UI |
| `http://127.0.0.1:5000/health` | Application liveness |
| `http://127.0.0.1:5000/ready` | Database readiness |
| `http://127.0.0.1:5000/api/tickets` | Ticket REST API |

```bash
python -m unittest discover -s tests -v
docker compose stop db
```

The named volume `opspulse_pgdata` survives container replacement. Avoid
`docker compose down -v` unless you intend to erase the local database.
The backup exercise stores database archives in the ignored `backups/` directory
and verifies a restore in a temporary database. A local archive alone does not
protect against disk failure, and PostgreSQL cluster roles are not included in
a single-database dump. Run the exercise while no other clients are modifying
tickets, so row counts remain stable.

This is a local learning environment. Authentication and production safeguards
are still pending.

## Project Status

🚧 Work in progress

## Contributing

See the [Conventional Commits guide](CONTRIBUTING.md) for message formats and OpsPulse examples.

## Author

Rachad Kouakou

GitHub: [rachadk1](https://github.com/rachadk1)
