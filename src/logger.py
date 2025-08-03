import json
import paho.mqtt.client as mqtt
import psycopg2

class Logger:
    """
    A comprehensive logging class that handles connections to both MQTT and TimescaleDB.

    This class provides methods to initialize and manage connections, and to log messages
    to both an MQTT topic and a TimescaleDB table.
    """
    def __init__(self, mqtt_config, timescale_config):
        """
        Initializes the Logger with configuration dictionaries.

        Args:
            mqtt_config (dict): A dictionary containing MQTT connection details.
            timescale_config (dict): A dictionary containing TimescaleDB connection details.
        """
        self.mqtt_config = mqtt_config
        self.timescale_config = timescale_config
        self.mqtt_client = None
        self.db_conn = None
        self.db_cursor = None

    def _on_connect(self, client, userdata, flags, rc):
        """Callback function for MQTT connection."""
        if rc == 0:
            print("Successfully connected to MQTT Broker!")
        else:
            print(f"Failed to connect to MQTT Broker, return code {rc}")

    def connect_mqtt(self):
        """Connects to the MQTT broker."""
        self.mqtt_client = mqtt.Client(self.mqtt_config['CLIENT_ID'])
        self.mqtt_client.on_connect = self._on_connect
        if self.mqtt_config.get('USERNAME') and self.mqtt_config.get('PASSWORD'):
            self.mqtt_client.username_pw_set(
                self.mqtt_config['USERNAME'],
                self.mqtt_config['PASSWORD']
            )

        try:
            self.mqtt_client.connect(
                self.mqtt_config['HOST'],
                self.mqtt_config['PORT']
            )
            self.mqtt_client.loop_start()  # Start the background loop for MQTT
        except Exception as e:
            print(f"Error connecting to MQTT: {e}")

    def connect_timescale(self):
        """Connects to the TimescaleDB database and creates the table if it doesn't exist."""
        try:
            self.db_conn = psycopg2.connect(
                host=self.timescale_config['DB_HOST'],
                dbname=self.timescale_config['DB_NAME'],
                user=self.timescale_config['DB_USER'],
                password=self.timescale_config['DB_PASS']
            )
            self.db_cursor = self.db_conn.cursor()
            print("Successfully connected to TimescaleDB!")

            # Create table if it doesn't exist
            create_table_query = f"""
            CREATE TABLE IF NOT EXISTS {self.timescale_config['TABLE_NAME']} (
                timestamp TIMESTAMPTZ NOT NULL,
                message JSONB
            );
            SELECT create_hypertable('{self.timescale_config['TABLE_NAME']}', 'timestamp', if_not_exists => TRUE);
            """
            self.db_cursor.execute(create_table_query)
            self.db_conn.commit()
            print(f"Table '{self.timescale_config['TABLE_NAME']}' is ready.")
        except Exception as e:
            print(f"Error connecting to TimescaleDB: {e}")

    def log(self, message):
        """
        Logs a message to both MQTT and TimescaleDB.

        Args:
            message (dict): The message to be logged. It should contain a 'timestamp' key.
        """
        try:
            # Publish to MQTT
            self.mqtt_client.publish(
                self.mqtt_config['TOPIC'],
                json.dumps(message)
            )

            # Insert into TimescaleDB
            insert_query = f"INSERT INTO {self.timescale_config['TABLE_NAME']} (timestamp, message) VALUES (%s, %s);"
            self.db_cursor.execute(insert_query, (message['timestamp'], json.dumps(message)))
            self.db_conn.commit()
            print(f"Log message saved to TimescaleDB: {message}")

        except Exception as e:
            print(f"Error logging message: {e}")

    def disconnect(self):
        """Disconnects from MQTT and TimescaleDB."""
        if self.mqtt_client:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
            print("Disconnected from MQTT.")
        if self.db_conn:
            self.db_cursor.close()
            self.db_conn.close()
            print("Disconnected from TimescaleDB.")