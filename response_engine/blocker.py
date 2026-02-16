import json
import os
import subprocess
import time
from kafka import KafkaConsumer

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
ALERTS_TOPIC = 'alerts'
DRY_RUN = os.getenv('DRY_RUN', 'false').lower() == 'true'

def get_consumer():
    max_retries = 10
    for i in range(max_retries):
        try:
            consumer = KafkaConsumer(
                ALERTS_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                auto_offset_reset='latest'
            )
            print(f"Connected to Kafka consumer at {KAFKA_BROKER}")
            return consumer
        except Exception as e:
            print(f"Failed to connect to Kafka (attempt {i+1}/{max_retries}): {e}")
            time.sleep(5)
    raise Exception("Could not connect to Kafka")

def block_ip(ip_address):
    # Using iptables to block the IP
    command = ["iptables", "-A", "INPUT", "-s", ip_address, "-j", "DROP"]
    
    if DRY_RUN:
        print(f"[DRY RUN] Would execute: {' '.join(command)}")
    else:
        try:
            subprocess.run(command, check=True)
            print(f"Blocked IP: {ip_address}")
        except subprocess.CalledProcessError as e:
            print(f"Failed to block IP {ip_address}: {e}")
        except FileNotFoundError:
             print(f"iptables not found (are you on Windows?): {' '.join(command)}")

if __name__ == "__main__":
    consumer = get_consumer()
    print(f"Listening for alerts on {ALERTS_TOPIC}...")
    
    for message in consumer:
        alert = message.value
        print(f"Received alert: {alert}")
        
        if alert.get('source_ip'):
            block_ip(alert['source_ip'])
