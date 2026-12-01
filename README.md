# AeonScan WMS - Backend



Django REST Framework backend for AeonScan Warehouse Management System.



The backend provides JWT authentication, role-based access control, warehouse location and pallet operations, shuttle information, and warehouse occupancy reporting.



## Repositories



- **Frontend:** https://github.com/atharva-pawar07/aeonscan-wms-ui

- **Backend:** https://github.com/atharva-pawar07/aeonscan-wms-api



## Technology Stack



- Python 3.11

- Django 5.2

- Django REST Framework

- Simple JWT

- SQLite for local development; PostgreSQL via DATABASE_URL for hosted deployment



## Features



- JWT-based authentication.

- Role-based access for Admin, Auditor and Technician.

- 5 Ã— 5 warehouse layout with one transfer point and 24 storage locations.

- Pallet loading and unloading operations.

- Prevention of duplicate pallet identifiers, barcodes and occupied storage locations.

- Shuttle status and battery information.

- Warehouse occupancy dashboard with seven-day sample history.

- Persistent database-backed warehouse records.



## Project Structure



```text

wms-api/

â”œâ”€â”€ accounts/

â”‚   â”œâ”€â”€ models.py

â”‚   â”œâ”€â”€ serializers.py

â”‚   â”œâ”€â”€ views.py

â”‚   â””â”€â”€ permissions.py

â”œâ”€â”€ config/

â”‚   â”œâ”€â”€ settings.py

â”‚   â””â”€â”€ urls.py

â”œâ”€â”€ dashboard/

â”œâ”€â”€ warehouse/

â”‚   â”œâ”€â”€ management/

â”‚   â”‚   â””â”€â”€ commands/

â”‚   â”‚       â”œâ”€â”€ seed_warehouse.py

â”‚   â”‚       â””â”€â”€ setup_evaluation.py

â”‚   â”œâ”€â”€ models.py

â”‚   â”œâ”€â”€ serializers.py

â”‚   â””â”€â”€ views.py

â”œâ”€â”€ .env.example

â”œâ”€â”€ evaluation.json

â”œâ”€â”€ manage.py

â””â”€â”€ requirements.txt

```



## Requirements



- Python 3.11

- pip

- Git



## Local Setup



Clone the repository:



```bash

git clone https://github.com/atharva-pawar07/aeonscan-wms-api.git

cd aeonscan-wms-api

```



Create and activate a virtual environment.



**Windows PowerShell:**



```powershell

py -3.11 -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



**Linux/macOS:**



```bash

python3.11 -m venv .venv

source .venv/bin/activate

```



Install dependencies:



```bash

python -m pip install -r requirements.txt

```



## Environment Configuration



Copy `.env.example` to `.env` and configure the values in your environment. The application reads environment variables; it does not automatically load `.env` files.



| Variable | Purpose |

|---|---|

| `DJANGO_SECRET_KEY` | Django secret key |

| `DJANGO_DEBUG` | Enables or disables debug mode |

| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames |

| `SQLITE_PATH` | Optional SQLite database file path |

| `CORS_ALLOWED_ORIGINS` | Comma-separated permitted frontend origins |



For local development, the default SQLite database is `db.sqlite3`.



## Database Setup



Apply migrations:



```bash

python manage.py migrate --noinput

```



Create evaluation demo accounts and warehouse data:



```bash

python manage.py setup_evaluation

```



The evaluation setup command reads these environment variables:



- `EVAL_ADMIN_USERNAME`

- `EVAL_ADMIN_PASSWORD`

- `EVAL_AUDITOR_USERNAME`

- `EVAL_AUDITOR_PASSWORD`

- `EVAL_TECHNICIAN_USERNAME`

- `EVAL_TECHNICIAN_PASSWORD`



All six variables must be provided. Passwords must be 12â€“128 characters and contain no whitespace.



The setup command creates three role-based demo accounts, 25 warehouse locations, eight sample pallets, one shuttle and seven sample occupancy snapshots. It is designed to be repeatable without duplicating existing demo records.



Use unique disposable passwords for evaluation. Do not commit real credentials or secrets.



## Run the Backend



```bash

python manage.py runserver 127.0.0.1:8000

```



API base URL:



`http://127.0.0.1:8000/api/`



Health check:



`http://127.0.0.1:8000/health/`



Django administration:



`http://127.0.0.1:8000/admin/`



## API Endpoints



All API endpoints require JWT authentication unless otherwise specified.



| Method | Endpoint | Description |

|---|---|---|

| GET | `/health/` | Unauthenticated service health check |

| POST | `/api/auth/login/` | Obtain JWT tokens |

| POST | `/api/auth/refresh/` | Refresh access token |

| GET | `/api/auth/me/` | Retrieve current user |
| GET | `/api/auth/users/` | List users (Admin only) |
| POST | `/api/auth/users/` | Create a user (Admin only) |
| GET | `/api/auth/users/<id>/` | Retrieve a user (Admin only) |
| PATCH | `/api/auth/users/<id>/` | Update user details or role (Admin only) |
| POST | `/api/auth/users/<id>/reset-password/` | Reset a user's password (Admin only) |
| POST | `/api/auth/users/<id>/deactivate/` | Deactivate a user (Admin only) |

| GET | `/api/warehouse/locations/` | Retrieve warehouse locations |

| GET | `/api/warehouse/shuttles/` | Retrieve shuttle information |

| POST | `/api/warehouse/load/` | Load a pallet |

| POST | `/api/warehouse/unload/` | Unload a pallet |

| GET | `/api/dashboard/` | Retrieve occupancy dashboard |



### Load a Pallet



`POST /api/warehouse/load/`



Example request:



```json

{

&#x20; "pallet_number": "PALLET-001",

&#x20; "barcode": "BARCODE-001",

&#x20; "product_name": "Sample Product",

&#x20; "quantity": 10,

&#x20; "destination_location": "B1"

}

```



### Unload a Pallet



`POST /api/warehouse/unload/`



Example request:



```json

{

&#x20; "location_code": "B1"

}

```



## Roles and Permissions



| Capability | Admin | Auditor | Technician |

|---|---:|---:|---:|

| View warehouse map | Yes | Yes | Yes |

| View pallet details | Yes | Yes | Yes |

| View shuttle information | Yes | Yes | Yes |

| Load pallets | Yes | No | Yes |

| Unload pallets | Yes | No | Yes |

| View occupancy dashboard | Yes | Yes | No |



The backend enforces permissions independently of frontend visibility.



## Dashboard History



The dashboard provides current occupied and free storage counts, occupancy percentage and seven-day occupancy snapshots.



The initial history generated by the evaluation setup is illustrative sample data, not historical sensor measurements.



## Evaluation Configuration



The repository includes `evaluation.json` to describe evaluator environment settings, setup commands and the API readiness endpoint.



The evaluation setup command runs after database migrations:



```bash

python manage.py setup_evaluation

```



The readiness endpoint is:



`/health/`



Demo credentials are supplied separately by the evaluation environment and are not stored in this repository.



## Verification



Run Django's system checks:



```bash

python manage.py check

```



Apply migrations:



```bash

python manage.py migrate --noinput

```



## Current Deployment Note



The current backend configuration uses SQLite for local development; PostgreSQL via DATABASE_URL for hosted deployment. A hosted deployment requiring persistent relational storage needs a persistent database configuration and corresponding deployment environment variables.



The local SQLite database and virtual environment are excluded from Git.



## License



This repository was created as part of the AeonScan WMS full-stack software engineering assessment.
