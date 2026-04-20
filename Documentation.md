# SQS Data Pipeline - ETL Tool Documentation

## Motivation for Programming Language: Python 3

For this ETL tool, **Python 3** was selected as the language of choice. The primary motivations for this decision are:

* **Rich AWS Ecosystem:** The `boto3` library is the industry standard for AWS interactions, providing robust, heavily tested methods for polling and managing SQS queues.

* **JSON/Dictionary Manipulation:** Python excels at handling dynamic schema variations (e.g., parsing varying JSON structures from the `route` and `locations` arrays) using native dictionary operations.

* **Maintainability & Readability:** Python's clean syntax allows for clear separation of concerns (Extraction, Transformation, Loading) into modular files, making the code highly readable for future maintainers.

## Architecture & Code Structure

The application is structured into modular components inside the `src/` directory:

* **`main.py`**: The orchestrator. It manages the ETL loop, polling messages, and ensuring idempotent execution (messages are only deleted from SQS *after* a successful database commit).

* **`sqs_client.py`**: Wraps the `boto3` logic, configuring the endpoint to point to LocalStack and implementing Long Polling to minimize API calls.

* **`transformer.py`**: Contains the core business logic. It normalizes varying incoming schemas (handling both string-based timestamps and Unix epoch timestamps) into the unified target `trip` structure.

* **`database.py`**: Manages the PostgreSQL connection using `psycopg2`, handles table initialization, and executes insertion queries.

## How to build the tool and build requirements

To build and run this tool, the host machine requires the following to be installed:

* **Docker & Docker Compose** (to run the LocalStack and PostgreSQL infrastructure)

* **Python 3.10+** (for the ETL execution environment)

*(Note: The Go environment is containerized in the run script, so a local Go installation is not strictly required).*

## How to configure the environment (if necessary)

The environment is containerized to ensure cross-platform reproducibility. The provided `docker-compose.yml` was modified to accommodate these requirements:

1. **Added PostgreSQL:** A `postgres:15-alpine` container was added to the compose file to serve as the persistent storage layer (**Bonus Point #1**).

2. **Pinned LocalStack Version:** The LocalStack image was pinned to `3.4.0` (from `latest`) to bypass recent breaking changes involving mandatory auth tokens in newer community images.

## How to run the tool

To achieve **Bonus Point #3**, the project includes an automated orchestration script. For Windows environments, a `run.ps1` PowerShell script is provided to execute the entire pipeline with a single command.

**Execution Steps:**

1. Open a PowerShell terminal in the project root.

2. Execute the run script: .\run.ps1

**What the script does automatically:**

1. Boots up LocalStack and PostgreSQL via `docker-compose up -d`.

2. Waits for the infrastructure to initialize.

3. Generates dummy AWS credentials and uses a temporary Docker container to compile and run the Go `message_generator` against LocalStack.

4. Creates a Python virtual environment (`venv`).

5. Installs the dependencies from `requirements.txt`.

6. Executes `src/main.py` to consume, transform, and persist the data.

*(Alternatively, standard `docker-compose up -d` and `python src/main.py` commands can be used on Linux/macOS after generating messages via the provided binaries).*

## How to use the tool (options, parameters, etc.)

The tool is designed to run as a cron-like command-line utility. It requires no manual parameters or arguments.

* Upon execution, it establishes connections to SQS and Postgres.

* It continuously long-polls the SQS queue for messages in batches.

* Malformed messages are gracefully caught, logged, and deleted from the queue to prevent poison-pill loops.

* Valid messages are transformed and persisted.

* Once the queue is completely empty, the script automatically terminates safely.

## Challenges while solving the problem

Several technical challenges were encountered and resolved during setup and implementation:

1. **LocalStack Licensing & Auth Tokens:**

* *Challenge:* Running the default `localstack/localstack` image pulled the `latest` version, which recently introduced a breaking change requiring an Auth Token, causing the container to crash with exit code 55.

* *Solution:* Explicitly pinned the image version to `3.4.0` in `docker-compose.yml` to ensure stable, offline execution.

2. **Go SDK Credential Chain Validation:**

* *Challenge:* The `message_generator.go` script failed to run against LocalStack because the AWS SDK requires valid credential providers, even if LocalStack ignores them.

* *Solution:* Injected dummy AWS credentials (`AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`) into the environment via the execution script prior to running the Go code.

3. **Cross-Platform Compilation (psycopg2):**

* *Challenge:* Installing `psycopg2-binary==2.9.7` via `pip` on Windows attempted to build the C-extensions from source, failing due to missing `pg_config` PostgreSQL development libraries.

* *Solution:* Removed the strict version pin for `psycopg2-binary` in `requirements.txt`, allowing `pip` to automatically fetch the newest pre-compiled `.whl` binary that matches the host's Python version, bypassing the need for local C compilers.

## Bonus Points Achieved

*  **Bonus #1:** Included PostgreSQL database setup within the `docker-compose` container configuration.

* **Bonus #2 & #3:** Provided automated, single-command run instructions (via PowerShell orchestrator) that natively handles container setup, message generation via Dockerized Go execution, and Python virtual environment management.