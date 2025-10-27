import os
import sys
import time
import logging
import importlib
import paho.mqtt.client as mqtt
from utils.validate_config import validate_config
from utils.common_utils import get_csv_path_daily, show_disk_usage_bar, get_log_path, cleanup_old_logs, set_log_file


# --- Verify command-line argument ---
if len(sys.argv) < 2:
    print("Usage: python mqtt_logger.py <config_file.json>")
    sys.exit(1)

# --- Load the specified config file ---
CONFIG_PATH = sys.argv[1]
# --- Validate configuration ---
config = validate_config(CONFIG_PATH)


mqtt_cfg = config["mqtt"]
log_cfg = config["logging"]

# === MQTT Setup ===
MQTT_HOST = mqtt_cfg["host"]
MQTT_PORT = mqtt_cfg["port"]
MQTT_TOPICS = mqtt_cfg["topics"]  # e.g. ["sensors/#"]
MQTT_CLIENT_ID = mqtt_cfg.get("client_id", "MQTTLogger")

# === Logging parameters ===
LOG_RETENTION_DAYS = log_cfg["log_retention_days"]
FILE_SUFFIX = log_cfg["file_suffix"]
HEADER = log_cfg.get("header", [])
TIME_STEP = log_cfg["time_step"]
BASE_FOLDER = log_cfg["base_folder"]
LOG_FOLDER = os.path.join(BASE_FOLDER, "logs")

os.makedirs(LOG_FOLDER, exist_ok=True)

# === Configure logger ===
log_path = get_log_path(LOG_FOLDER)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_path, mode="a"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)
logger.info("[main] Starting MQTT Data Logger")
logger.info(f"[main] Using configuration file: {CONFIG_PATH}")



DATA_BUFFER = {}  # Store recent sensor readings

# === MQTT Callbacks ===
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logger.info(f"[mqtt] Connected to broker at {MQTT_HOST}:{MQTT_PORT}")
        for topic in MQTT_TOPICS:
            client.subscribe(topic)
            logger.info(f"[mqtt] Subscribed to topic: {topic}")
    else:
        logger.error(f"[mqtt] Failed to connect (code={rc})")

def on_message(client, userdata, msg):
    global DATA_BUFFER
    try:
        topic = msg.topic
        payload = msg.payload.decode("utf-8").strip()
        short_key = topic.split("/")[-1]  # e.g. "sensors/temp_1" → "temp_1"
        DATA_BUFFER[short_key] = payload
        logger.info(f"[mqtt] {topic} = {payload}")
    except Exception as e:
        logger.error(f"[mqtt] Error parsing message: {e}")

print(MQTT_CLIENT_ID)



try:
    device_module = importlib.import_module("utils.device_specific_func")
    device_func = getattr(device_module, mqtt_cfg["device_name"])
except (ImportError, AttributeError):
    logger.error(f"[main] Could not load device function '{mqtt_cfg['device_name']}' from utils/device_specific_func.py")
    sys.exit(1)





# === Initialize MQTT Client ===
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, MQTT_CLIENT_ID)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
except Exception as e:
    logger.error(f"[main] Failed to connect to MQTT broker: {e}")
    sys.exit(1)

client.loop_start()






# === Main Loop ===
try:
    while True:
        # Rotate log daily
        new_log_path = get_log_path(LOG_FOLDER)
        set_log_file(new_log_path)
        cleanup_old_logs(LOG_FOLDER, LOG_RETENTION_DAYS)

        # Prepare CSV file for daily logging
        CSV_FILE = get_csv_path_daily(base_folder=BASE_FOLDER, file_suffix=FILE_SUFFIX, header=HEADER)

        # Show disk usage
        show_disk_usage_bar("/")
        show_disk_usage_bar("/mnt/data_storage")

        # Write data buffer to CSV
        device_func(data_buffer=DATA_BUFFER, csv_file=CSV_FILE, header=HEADER)

        logger.info(f"[main] Waiting {TIME_STEP}s before next write...")
        time.sleep(TIME_STEP)

except KeyboardInterrupt:
    logger.info("[main] 🛑 Stopped by user (Ctrl+C).")
finally:
    client.loop_stop()
    client.disconnect()
    logger.info("[main] ✅ MQTT client disconnected.")




'''
⚠️ Minor Issues & Fixes
1. DATA_BUFFER may cause data races

Since client.loop_start() runs MQTT callbacks in another thread,
and your main loop reads from DATA_BUFFER at the same time,
you can get rare “dictionary changed size during iteration” errors or corrupted states.

Fix: Use a simple lock.


import threading
DATA_BUFFER = {}
DATA_LOCK = threading.Lock()

def on_message(client, userdata, msg):
    global DATA_BUFFER
    try:
        topic = msg.topic
        payload = msg.payload.decode("utf-8").strip()
        short_key = topic.split("/")[-1]
        with DATA_LOCK:
            DATA_BUFFER[short_key] = payload
        logger.info(f"[mqtt] {topic} = {payload}")
    except Exception as e:
        logger.error(f"[mqtt] Error parsing message: {e}")
        
'''