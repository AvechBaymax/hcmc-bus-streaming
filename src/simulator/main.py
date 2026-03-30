import os
import json
import time
from google.cloud import pubsub_v1
from dotenv import load_dotenv

# Load the key in .env
load_dotenv()
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
TOPIC_ID = os.getenv("PUBSUB_TOPIC_ID")

# Create the Publisher with the topic
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

PATH = "data/sample_data.jsonl"

def stream_bus_data():
    print(f"Starting to Push data to topic - {TOPIC_ID}")

    try:
        with open(PATH, 'r', encoding='utf-8') as file:
            for line in file:
                if not line.strip():
                    continue
                bus_record = json.loads(line.strip())
                speed_payload = {
                    "vehicle": bus_record.get("vehicle"),
                    "lat": float(bus_record.get("lat", bus_record.get("X", 0))),
                    "lng": float(bus_record.get("lng", bus_record.get("y", 0))),
                    "heading": float(bus_record.get("heading", 0)),
                    "speed": float(bus_record.get("speed", 0)),
                    "timestamp": bus_record.get("datetime")
                }
                
                data_bytes = json.dumps(speed_payload).encode("utf-8")
                future = publisher.publish(topic_path, data_bytes)
                message_id = future.result()
                print(f"[Đã gửi] Xe {speed_payload['vehicle']} | ID: {message_id}")
                    
                # Tạm dừng 1 giây để giả lập thời gian thực
                time.sleep(1)


    except FileNotFoundError:
        print(f"File Path Not Found - {PATH}.")
    except Exception as e:
        print(f"Status Error: {e}")

if __name__ == "__main__":
    stream_bus_data()