# MQTT-based Data Logger

This project is a **Python-based MQTT data logger** designed to subscribe to and record real-time sensor data published to an MQTT broker. It runs continuously on a **Linux-based mini PC (ECS-1841)** and automatically logs incoming data into daily .log and .csv files.

> More details are explained in my [MQTT Logger Project GitHub Page](https://hngjesse.github.io/Mqtt_loggers/).

---

## Features

- A single reusable script `mqtt_logger.py` that supports multiple devices via configuration files.
- Customizable device-specific logic modularized under `utils/device_specific_func.py`
- Fully configurable setup via **JSON**, no hardcoded parameters.
- Supports multiple topics and wildcard subscriptions (e.g. sensors/#).
- Automatic daily CSV rotation and log cleanup.
- Background execution via `systemd`.
- Centralized utilities under `utils/` (e.g. logging, validation, and disk monitoring).
- Automatic configuration validation via `utils/validate_config.py`.
- Compatible with any MQTT broker (e.g. Mosquitto, HiveMQ, EMQX, etc.).


---

## File Structure

```
Mqtt_loggers/
│
├── mqtt_logger.py
│
├── configs/
│   ├── water_cooled_pv_conf.json
│   └── other_device_conf.json
│
└── utils/
    ├── __init__.py
    ├── common_utils.py
    ├── device_specific_func.py
    └── validate_config.py

```

---

## JSON configuration file
All device and communication settings are now handled in `.json` configuration files inside `/configs`.

### Example
```json
{
  "mqtt": {
    "host": "192.168.1.14",
    "port": 1883,
    "topics": ["sensors/#"],
    "client_id": "esp32_logger",
    "device_name": "water_cooled_pv"
  },
  "logging": {
    "base_folder": "/mnt/data_storage/Mqtt_loggers/data_storage/water_cooled_pv",
    "log_retention_days": 7,
    "file_suffix": "water_cooled_pv",
    "time_step": 3,
    "header": [
      "timestamp",
      "temp_1",
      "temp_2",
      "temp_3",
      "temp_4",
      "temp_5",
      "temp_6",
      "temp_7",
      "temp_8",
      "temp_9",
      "temp_10",
      "water_level",
      "irradiance",
      "ssr_status"
    ]
  }
}
```





## Running the Script

### Prerequisites
- Python 3.8+  
- `paho-mqtt` (≥ 2.1.0)

```
pip install paho-mqtt
```

### Run the script manually
```
python mqtt_logger.py configs/x_conf.json
```
### Run as a background service

- Create a systemd service

```
sudo nano /etc/systemd/system/x_logger.service
```

- Then paste the following configuration.

```
[Unit]
Description=X Data Logger
After=network.target

[Service]
Type=simple
User=utar-mini-pc
WorkingDirectory= path/to/your/Mqtt_loggers
ExecStart= path/to/your/environment/of/python mqtt_logger.py configs/x_conf.json
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
```

- Enable and start the service

```
sudo systemctl enable x_logger.service
sudo systemctl start x_logger.service
```

- Check status of `x_logger.service`
```
sudo systemctl status x_logger.service
```

- Tail the log
```
journalctl -u x_logger.service -f -o cat
```

- Stop and remove the service
```
sudo systemctl stop x_logger.service
sudo systemctl disable x_logger.service
sudo rm /etc/systemd/system/x_logger.service
sudo systemctl daemon-reload
```

- Verify that it has been removed
```
systemctl status x_logger.service
```

---

## Permissions

- Make sure your user has access to the serial port
```
sudo usermod -a -G dialout user
```

---

## Log Rotation & Retention

- Logs are saved daily in `logs/YYYY-MM-DD.log`

- Older logs beyond the retention period (default: 30 days) are automatically deleted

---
## Data Colelction

- All collected data are stored in `data_storage`

---

## Notes

- Update the **JSON** config to change IP address, port, subscribed topic, or logging paths.
- To adjust polling rate, edit `"time_step"` in the config file.
- Each device can have its own independent config and `systemd` service for parallel data logging.

---

# Git Cheat Sheet

---

## Initialize and Push
```
cd /mnt/data_storage/Modbus_loggers
git init
git branch -m main
git remote add origin https://github.com/hngjesse/Modbus_loggers.git
git add .
git commit -m "Initial commit: Modbus logger with JSON config"
git push -u origin main
```

---

## Update repo
```
git add .
git commit -m "Updated configuration handling and utils"
git push
```

---

## Create a .gitignore file
```
nano .gitignore
```
## Paste the following lines
```
# Ignore system & editor files
__pycache__/
*.pyc
*.pyo
*.DS_Store
.vscode/
.idea/

# Ignore local data and logs
data_storage/
*.csv
*.log

# Ignore virtual environments
venv/
.env/

# Ignore temporary configs (if any)
*.bak
```

---

## To clone this repo on another computer
```
git clone https://github.com/hngjesse/Modbus_loggers.git
```

---

## License

This project is intended for internal use in industrial and solar monitoring systems.
All rights reserved © 2025 — Hng Jesse.