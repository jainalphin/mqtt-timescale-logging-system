MQTT & TimescaleDB Logging System

This repository provides a robust and well-structured logging system that captures and stores log messages using an MQTT broker and a TimescaleDB database.
Features

1. **Modular Design:** The Logger class encapsulates all the logic for connecting to both MQTT and TimescaleDB.
2. **Centralized Configuration:** All connection details and logging parameters are managed in a single logging_config.yaml file.
3. **Real-time Messaging:** Uses MQTT to publish logs, enabling real-time stream processing.
4. **Time-series Database:** Stores log data in TimescaleDB, a time-series database optimized for large volumes of time-stamped data.

Setup

1. Clone the repository: <br>
    `git clone <repository-url>`

2. Navigate to the project directory: <br>
    `cd logging_system`

3. Install dependencies: <br>
    `pip install -r requirements.txt`

4. Configure the system: <br>
    Edit the `config/logging_config.yaml` file with your specific MQTT and TimescaleDB credentials.

5. Run the logger: <br>
    `python src/main.py`