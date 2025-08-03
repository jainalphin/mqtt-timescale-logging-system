import time
import datetime
import yaml

from constants import tz
from src.logger import Logger

def load_config(config_file):
    """
    Loads the configuration from a YAML file.

    Args:
        config_file (str): The path to the configuration file.

    Returns:
        dict: The loaded configuration dictionary.
    """
    with open(config_file, 'r') as file:
        return yaml.safe_load(file)

if __name__ == "__main__":
    config = load_config('config/logging_config.yaml')

    mqtt_cred = config['MQTT']
    timescale_cred = config['TIMESCALE']
    log_interval = config['LOGGING_SETTINGS']['LOG_INTERVAL']

    logger = Logger(mqtt_cred, timescale_cred)
    logger.connect_mqtt()
    logger.connect_timescale()

    i = 0
    try:
        while True:
            # Create a log message with a timestamp
            message = {
                'timestamp': str(datetime.datetime.now(tz)),
                'log_id': i,
                'log_message': f'This is a demo log entry {i}'
            }

            logger.log(message)
            i += 1
            time.sleep(log_interval)

    except KeyboardInterrupt:
        print("\nExiting logging system...")
    finally:
        logger.disconnect()
