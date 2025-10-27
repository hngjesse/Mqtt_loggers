import json
import sys
from jsonschema import validate, ValidationError

# --- JSON schema for MQTT data logger ---
schema = {
    "type": "object",
    "properties": {
        "mqtt": {
            "type": "object",
            "properties": {
                "host": {"type": "string"},
                "port": {"type": "integer"},
                "topics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1
                },
                "client_id": {"type": "string"},
                "device_name": {"type": "string"},
                "username": {"type": ["string", "null"]},
                "password": {"type": ["string", "null"]}
            },
            "required": ["host", "port", "topics", "client_id", "device_name"]
        },

        "logging": {
            "type": "object",
            "properties": {
                "base_folder": {"type": "string"},
                "log_retention_days": {"type": "integer"},
                "file_suffix": {"type": "string"},
                "time_step": {"type": "number"},
                "header": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1
                }
            },
            "required": ["base_folder", "log_retention_days", "file_suffix", "time_step", "header"]
        }
    },
    "required": ["mqtt", "logging"]
}


# --- Validator function ---
def validate_config(config_path: str) -> dict:
    """Validate and return MQTT JSON config, with robust error handling."""
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {config_path}")
        sys.exit(1)
    except PermissionError:
        print(f"❌ Permission denied when trying to read: {config_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ JSON syntax error in {config_path}: {e}")
        sys.exit(1)

    try:
        validate(instance=config, schema=schema)
    except ValidationError as e:
        print(f"❌ Invalid config: {e.message}")
        sys.exit(1)

    print(f"✅ Config file '{config_path}' validated successfully.")
    return config


# --- If run directly ---
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python validate_config.py <config_path>")
        sys.exit(1)
    config_path = sys.argv[1]
    validate_config(config_path)

