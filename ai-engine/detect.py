import json
import os
import joblib
import numpy as np
import time
from kafka import KafkaConsumer, KafkaProducer

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
TRAFFIC_TOPIC = 'network-traffic'
ALERTS_TOPIC = 'alerts'
MODEL_PATH = 'model.joblib'

def get_consumer():
    max_retries = 10
    for i in range(max_retries):
        try:
            consumer = KafkaConsumer(
                TRAFFIC_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                auto_offset_reset='latest'
            )
            print(f"Connected to Kafka consumer at {KAFKA_BROKER}")
            return consumer
        except Exception as e:
            print(f"Failed to connect to Kafka consumer (attempt {i+1}/{max_retries}): {e}")
            time.sleep(5)
    raise Exception("Could not connect to Kafka consumer")

def get_producer():
    max_retries = 10
    for i in range(max_retries):
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            print(f"Connected to Kafka producer at {KAFKA_BROKER}")
            return producer
        except Exception as e:
            print(f"Failed to connect to Kafka producer (attempt {i+1}/{max_retries}): {e}")
            time.sleep(5)
    raise Exception("Could not connect to Kafka producer")

def preprocess_packet(packet):
    # Features must match training: [src_port, dst_port, packet_length, protocol_num]
    protocol_map = {"TCP": 6, "UDP": 17}
    protocol_num = protocol_map.get(packet.get('protocol'), 0)
    
    return [
        packet.get('src_port', 0),
        packet.get('dst_port', 0),
        packet.get('length', 0),
        protocol_num
    ]

if __name__ == "__main__":
    # Ensure model exists
    if not os.path.exists(MODEL_PATH):
        print("Model not found. Running training script...")
        import train
        train.generate_dummy_data() # This imports and runs logic if designed right, but let's just run the main block of train.py via subprocess or expect it to be there. 
        # Actually simplest is just to run the logic from train
        # For now, let's assume we run train.py during build or before start.
        # But for robustness in docker, we can just run it here if missing.
        import subprocess
        subprocess.run(["python", "train.py"])

    print("Loading model...")
    clf = joblib.load(MODEL_PATH)
    
    consumer = get_consumer()
    producer = get_producer()

    print(f"Listening on {TRAFFIC_TOPIC}...")
    
    for message in consumer:
        packet = message.value
        features = preprocess_packet(packet)
        
        # Predict
        # Reshape to 2D array
        prediction = clf.predict([features])[0]
        
        if prediction == 1:
            print(f"ALERT: Malicious traffic detected from {packet.get('src_ip')}")
            alert = {
                "timestamp": time.time(),
                "severity": "high",
                "type": "AI_DETECTION",
                "message": f"Malicious traffic detected from {packet.get('src_ip')} to {packet.get('dst_ip')}",
                "source_ip": packet.get('src_ip'),
                "destination_ip": packet.get('dst_ip'),
                "packet_details": packet
            }
            producer.send(ALERTS_TOPIC, alert)
