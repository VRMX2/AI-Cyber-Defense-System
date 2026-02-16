import psutil
import time
import socket
import json
import os
import threading
from scapy.all import sniff, IP, TCP, UDP
from kafka import KafkaProducer

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
TRAFFIC_TOPIC = 'network-traffic'
METRICS_TOPIC = 'system-metrics'
INTERFACE = os.getenv('INTERFACE', 'eth0')  # Default to eth0, but in docker host mode it might differ

def get_producer():
    max_retries = 10
    for i in range(max_retries):
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            print(f"Connected to Kafka at {KAFKA_BROKER}")
            return producer
        except Exception as e:
            print(f"Failed to connect to Kafka (attempt {i+1}/{max_retries}): {e}")
            time.sleep(5)
    raise Exception("Could not connect to Kafka")

producer = get_producer()
hostname = socket.gethostname()

def process_packet(packet):
    try:
        if IP in packet:
            ip_layer = packet[IP]
            protocol = "OTHER"
            src_port = 0
            dst_port = 0
            
            if TCP in packet:
                protocol = "TCP"
                src_port = packet[TCP].sport
                dst_port = packet[TCP].dport
            elif UDP in packet:
                protocol = "UDP"
                src_port = packet[UDP].sport
                dst_port = packet[UDP].dport

            packet_data = {
                "timestamp": time.time(),
                "src_ip": ip_layer.src,
                "dst_ip": ip_layer.dst,
                "protocol": protocol,
                "src_port": src_port,
                "dst_port": dst_port,
                "length": len(packet),
                "hostname": hostname
            }
            producer.send(TRAFFIC_TOPIC, packet_data)
            # print(f"Sent packet: {packet_data}") # Verbose logging
    except Exception as e:
        print(f"Error processing packet: {e}")

def start_sniffing():
    print(f"Starting packet capture on interface {INTERFACE}...")
    # store=0 to avoid memory leak
    try:
        sniff(iface=INTERFACE, prn=process_packet, store=0)
    except Exception as e:
        print(f"Sniffing error (might need privileged mode or correct interface): {e}")

def monitor_system():
    print("Starting system metrics collection...")
    while True:
        metrics = {
            "timestamp": time.time(),
            "hostname": hostname,
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "bytes_sent": psutil.net_io_counters().bytes_sent,
            "bytes_recv": psutil.net_io_counters().bytes_recv
        }
        producer.send(METRICS_TOPIC, metrics)
        # print(f"Sent metrics: {metrics}")
        time.sleep(4)

if __name__ == "__main__":
    # Start sniffing in a separate thread
    sniff_thread = threading.Thread(target=start_sniffing, daemon=True)
    sniff_thread.start()

    # Run system monitoring in main thread
    monitor_system()
