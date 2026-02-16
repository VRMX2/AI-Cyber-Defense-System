from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import asyncio
import json
import os
from kafka import KafkaConsumer
import models
from database import SessionLocal, engine

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Kafka Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
ALERTS_TOPIC = 'alerts'
METRICS_TOPIC = 'system-metrics'

async def consume_alerts():
    consumer = KafkaConsumer(
        ALERTS_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset='latest'
    )
    print("Started consuming alerts...")
    for message in consumer:
        data = message.value
        db = SessionLocal()
        try:
            alert = models.Alert(
                severity=data.get('severity'),
                type=data.get('type'),
                message=data.get('message'),
                source_ip=data.get('source_ip'),
                destination_ip=data.get('destination_ip'),
                details=data.get('packet_details')
            )
            db.add(alert)
            db.commit()
            print("Alert saved to DB")
        except Exception as e:
            print(f"Error saving alert: {e}")
        finally:
            db.close()

async def consume_metrics():
    consumer = KafkaConsumer(
        METRICS_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset='latest'
    )
    print("Started consuming metrics...")
    for message in consumer:
        data = message.value
        db = SessionLocal()
        try:
            log = models.SystemLog(
                hostname=data.get('hostname'),
                cpu_percent=data.get('cpu_percent'),
                memory_percent=data.get('memory_percent'),
                bytes_sent=data.get('bytes_sent'),
                bytes_recv=data.get('bytes_recv')
            )
            db.add(log)
            db.commit()
        except Exception as e:
            print(f"Error saving log: {e}")
        finally:
            db.close()

@app.on_event("startup")
async def startup_event():
    # Run consumers in background
    asyncio.create_task(consume_alerts())
    asyncio.create_task(consume_metrics())

@app.get("/alerts")
def get_alerts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Alert).order_by(models.Alert.timestamp.desc()).offset(skip).limit(limit).all()

@app.get("/metrics")
def get_metrics(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.SystemLog).order_by(models.SystemLog.timestamp.desc()).offset(skip).limit(limit).all()

@app.get("/")
def read_root():
    return {"status": "Backend is running"}
