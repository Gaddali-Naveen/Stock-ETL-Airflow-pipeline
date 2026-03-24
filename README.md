# Automated Stock Price ETL with Airflow DAGs & PostgreSQL

- Stock Data ETL Pipeline Project with Airflow & PostgreSQL

## Project Overview
This project demonstrates an end-to-end ETL pipeline for stock market data using **Python, Pandas, PostgreSQL, and Apache Airflow**. The pipeline extracts data for multiple stock symbols, transforms it by calculating daily returns, moving averages, and high-low ranges, and loads it into a PostgreSQL database. Airflow DAGs schedule these tasks automatically, ensuring a robust, production-ready workflow.

The project highlights practical skills in:
- ETL design and implementation
- Airflow DAG creation and task dependency management
- Airflow XComs for cross-task data sharing
- PostgreSQL database interaction
- Dockerized local development environment

---

## Tools used
- **Python 3.12**
- **Pandas** for data manipulation
- **SQLAlchemy + psycopg2** for PostgreSQL integration
- **Apache Airflow 2.10.2** for workflow orchestration
- **PostgreSQL 13** as the database
- **Docker & Docker Compose** for containerized environment
- **PgAdmin** for database visualization

---

## Data Source

Stock data is sourced using the **Alpha Vantage API (TIME_SERIES_DAILY VINTAGE API)**.  
- Provides historical stock prices, volumes, and other financial metrics.  
- API handles multiple stock symbols including `AAPL`, `MSFT`, and `GOOG`.  
- Data is fetched programmatically in the `extract.py` module.  

> **Alpha Vantage:** [https://www.alphavantage.co](https://www.alphavantage.co)  
> An API key is required to access stock data.

---

## ETL Process with Apache Airflow

### 1. Overview

The ETL pipeline automates daily workflows for multiple stock symbols:

- Extracts data from the Alpha Vantage API.
- Transforms it to include analytical metrics like daily returns and moving averages.
- Loads it into PostgreSQL for further analysis.
- Orchestrates the pipeline with Airflow, handling scheduling, dependencies, retries, and logging.

---

### 2. 🗂️ DAG Overview

This project includes three Airflow DAG implementations showcasing different levels of workflow complexity.

### DAG 1: Basic Parallel ETL (Simple)
-Graph of Dag1 after running
- Each stock symbol is processed with a single PythonOperator that performs Extract → Transform → Load in one task.
- Tasks are independent and run in parallel.
- Ideal for simple, modular ETL workflows.

---

### DAG 2: TaskGroup Orchestration (Intermediate)
-Graph of Dag2 after running
- Uses a TaskGroup to organize ETL tasks for multiple stocks.
- Includes start and end tasks for better visibility and control.
- Tasks inside the group run in parallel for improved performance.
- Suitable for production-grade orchestration, though E-T-L steps remain tightly coupled.

---

### DAG 3: Advanced ETL with XComs (Production-Ready)
-Graph of Dag3 after running
- Each stock symbol has separate Extract, Transform, and Load tasks.
- Tasks communicate via Airflow XComs, allowing granular control and better failure isolation.
- Enables retrying only failed stages (e.g., Load failure does not require rerunning Extract/Transform).
- file name in airflow dag folder = Advance_Dag.py
- Gantt Diagram of Advance Dag
---

### 3. ETL Workflow Steps

The ETL process is divided into three main steps: Extract, Transform, and Load.


#### 3.1 Extract
- Fetches stock data from Alpha Vantage for symbols `AAPL`, `MSFT`, `GOOG`.
- Extracted fields: `date`, `open`, `high`, `low`, `close`, `volume`.
- Handles network errors, retries, and missing data gracefully.

#### 3.2 Transform
- Cleans and prepares data:
  - Handles missing values.
  - Removes duplicate records.
- Feature engineering:
  - **Daily Returns:** Percentage change of closing prices.
  - **Moving Averages:** 7-day and 30-day trends.
  - **High-Low Range:** Measures volatility.
  - **7-Day Volume Moving Average:** Smooths trading volume.
- Ensures chronological integrity.

#### 3.3 Load
- Loads data into PostgreSQL `stock_data` table.
- Creates table if it doesn’t exist.
- Uses append/UPSERT strategy to preserve historical data.
- Properly manages database connections.


---

### 4. Airflow Orchestration


- **Task Creation:** Each stock symbol has dedicated Extract, Transform, and Load tasks.
- **Dependencies:** 
  - Independent E-T-L sequences run in parallel.
  - `start_pipeline` triggers all tasks, `end_pipeline` waits for completion.
- **Retries & Error Handling:** 1 retry with 3–5 min delay, detailed logging.
- **Scheduling:** Daily execution using `@daily`.

- **Gantt Diagram of Dag2:**

- **Process Diagram:**


---

### 5. Monitoring and Logging

- **Airflow UI Features:**
  - Graph View for task dependencies.
  - Gantt Chart for task durations.
  - Detailed logs for troubleshooting.
- **Task Status Indicators:** Green = Success, Red = Failure, Yellow = Retry.

---

## 6. SQL Analysis on Stock Data

- Performs both basic and advanced SQL queries on PostgreSQL.
- Derives insights like trend detection, cumulative returns, volatility, and correlations.
- Demonstrates aggregation, filtering, window functions, and complex querying.
- Supports actionable insights for portfolio analysis and decision-making.

---

### 7. Advantages of Using Airflow

- Automates daily ETL pipelines.
- Provides task dependency management and retries.
- Real-time monitoring and logging.
- Easily extensible for new stock symbols or transformations.
- Supports both parallel and sequential workflows for flexibility and scalability.

---

### 8. Summary

This project showcases a complete Airflow-based ETL pipeline for stock data using **Alpha Vantage API** and **PostgreSQL**:

- **Extract:** Fetch daily stock prices and volume.  
- **Transform:** Compute analytical metrics (daily returns, moving averages, high-low ranges).  
- **Load:** Insert into PostgreSQL with append/UPSERT strategy.  
- **Orchestrate:** Airflow DAGs manage tasks with TaskGroups and XComs.  
- **Analyze:** SQL queries for trend detection, volatility, cumulative returns, and correlation insights.  
- **Scalable & Reusable:** Modular design allows adding new stock symbols or datasets easily.  
- **Portfolio-Ready:** Demonstrates full end-to-end data engineering workflow.

---

## Project Context

This project is part of my professional portfolio and demonstrates a production-grade **Airflow ETL pipeline** for stock market data.

Key skills reflected:
- Workflow orchestration with Airflow DAGs and TaskGroups
- Modular ETL design using Python functions
- PostgreSQL integration for structured storage
- SQL analytics and reporting
- Real-time data ingestion from Alpha Vantage API
- End-to-end pipeline automation and monitoring
