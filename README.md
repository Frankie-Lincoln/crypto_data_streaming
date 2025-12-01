## 📄 README: Real-Time Crypto Trading Data Pipeline

### 💡 Project Overview

This project implements a scalable, real-time data streaming pipeline on Google Cloud Platform (GCP) to ingest live crypto trading tick data via a WebSocket, using **Cloud Pub/Sub** for messaging durability and **BigQuery** for analysis.

### 🧱 Architecture Achieved

The current architecture is a classic **Real-Time Streaming** pattern:

1.  **Data Source:** Binance WebSocket Combined Stream (for multiple symbols).
2.  **Producer:** Python script (`producer.py`) running locally (soon to be Cloud Run).
3.  **Messaging Layer:** Google Cloud Pub/Sub Topic (`realtime-crypto-trades`).
4.  **Destination:** BigQuery Subscription writing directly to the target table.
5.  **Storage:** BigQuery Dataset (`crypto_analysis`) and Table (`crypto_analysis.trades`).

---

### 🚀 Setup Status (Local Testing Complete)

| Component | Status | Details |
| :--- | :--- | :--- |
| **GCP Project** | ✅ Configured | Required APIs enabled. |
| **BigQuery Setup** | ✅ Complete | Dataset `crypto_analysis` and partitioned table `trades` created. |
| **Pub/Sub Topic** | ✅ Created | Topic `realtime-crypto-trades` defined. |
| **IAM/Permissions** | ✅ Granted | Pub/Sub Service Agent has **BigQuery Data Editor** role. |
| **Producer Script** | ✅ Functional | `producer.py` successfully connects to WebSocket, transforms data, and publishes to Pub/Sub. |
| **End-to-End Test**| ✅ **SUCCESS** | Local script is actively streaming data into the BigQuery table. |

---

### 🛠️ Key Files and Code

The primary logic is contained in the following files:

| File | Purpose | Key Content |
| :--- | :--- | :--- |
| `producer.py` | Connects to Binance WebSocket, parses JSON, and publishes to Pub/Sub. | Handles combined streams using a `SUBSCRIBE` message. |
| `requirements.txt` | Defines Python dependencies. | `websocket-client`, `google-cloud-pubsub` |
| `bigquery_schema.sql`| SQL used to define the destination table. | `event_time`, `symbol`, `price` (NUMERIC), `quantity` (NUMERIC). |

### ⚙️ BigQuery Table Schema

The destination table (`crypto_analysis.trades`) schema is defined to ensure data fidelity:

| Column Name | Data Type | Partitioning |
| :--- | :--- | :--- |
| `event_time` | `TIMESTAMP` | Partitioned by Date |
| `symbol` | `STRING` | |
| `price` | `NUMERIC` | |
| `quantity` | `NUMERIC` | |
| `exchange` | `STRING` | |

---

### ⏭️ Next Steps (Deployment and Production Readiness)

The current local setup must be converted into a production service for reliable 24/7 operation.

1.  **Containerization:** Create the **`Dockerfile`** to package `producer.py`.
2.  **Cloud Run Deployment:** Deploy the containerized service to **Cloud Run**.
3.  **Monitoring:** Implement Cloud Monitoring alarms on the Pub/Sub subscription.