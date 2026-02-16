from sqlalchemy import Column, Integer, String, Float, JSON, DateTime
from sqlalchemy.sql import func
from database import Base

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    severity = Column(String)
    type = Column(String)
    message = Column(String)
    source_ip = Column(String)
    destination_ip = Column(String)
    details = Column(JSON)

class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    hostname = Column(String)
    cpu_percent = Column(Float)
    memory_percent = Column(Float)
    bytes_sent = Column(Float)
    bytes_recv = Column(Float)
