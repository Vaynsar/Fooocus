from __future__ import annotations

from sqlalchemy import JSON, TIMESTAMP, Column, Integer, String, Text, Interval
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class MissionLog(Base):
    __tablename__ = "mission_logs"

    id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP)
    mission_type = Column(String(100))
    duration = Column(Interval)
    outcome = Column(Text)
    lessons_learned = Column(Text)


class SystemVersion(Base):
    __tablename__ = "system_versions"

    id = Column(Integer, primary_key=True)
    component = Column(String(100))
    version = Column(String(50))
    changes = Column(Text)
    performance_metrics = Column(JSON)


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    relationship = Column(String(100))
    threat_level = Column(Integer)
    last_interaction = Column(TIMESTAMP)
