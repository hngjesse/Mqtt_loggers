import logging
import time



logger = logging.getLogger(__name__)



def water_cooled_pv(data_buffer, csv_file, header):
    """
    Write buffered MQTT data into the daily CSV file.

    Args:
        data_buffer (dict): Latest key-value pairs from MQTT messages.
        csv_file (str): Path to the CSV file for the current day.
        header (list): Column headers (first is usually 'timestamp').
    """
    try:
        if not data_buffer:
            logger.warning("[water_cooled_pv] No data to log — buffer empty.")
            return

        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        row = [timestamp]

        # Fill in columns in the same order as the header
        for h in header[1:]:
            row.append(data_buffer.get(h, ""))

        with open(csv_file, "a") as f:
            f.write(",".join(map(str, row)) + "\n")

        logger.info(f"[water_cooled_pv] Logged {len(header)-1} values to CSV: {csv_file}")

    except Exception as e:
        logger.error(f"[water_cooled_pv] Failed to write CSV: {e}")