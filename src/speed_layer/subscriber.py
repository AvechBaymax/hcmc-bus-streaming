import os
import json
from google.cloud import pubsub_v1
import firebase_admin
from firebase_admin import credentials, db
from dotenv import load_dotenv

# Take the key from .env
load_dotenv()
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
SUBSCRIPTION_ID = "bus-gps-sub"
FIREBASE_URL = os.getenv("FIREBASE_DB_URL")

#Initialize the firebase
if not firebase_admin._apps:
    print("Being Connected to Firebase...")
    cred = credentials.ApplicationDefault()
    firebase_admin.initialize_app(cred, options={
        'databaseURL': FIREBASE_URL
    })

# Create the Subscriber Client
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

def callback(message):
    try:
        data = json.loads(message.data.decode("utf-8"))
        vehicle_id = data.get("vehicle")
        ref = db.reference(f'live_buses/{vehicle_id}')
        ref.set(data)
        
        print(f"[Đã thả vào Firebase] Xe {vehicle_id} - Tốc độ: {data.get('speed')} km/h")
    except Exception as e:
        print(f"Error Status: {e}")

# 4. Bật chế độ lắng nghe liên tục 24/7
print(f"Being Listened to the Publisher: {SUBSCRIPTION_ID}...")
streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)

try:
    streaming_pull_future.result() # Lệnh này giữ cho chương trình không bị tắt
except KeyboardInterrupt:
    streaming_pull_future.cancel()
    print("\nĐã tắt Subscriber.")