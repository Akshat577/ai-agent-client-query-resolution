import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Conversation(Base):
    """Stores client multi-turn conversation sessions."""

    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = Column(String(64), index=True, nullable=False, default="client_default")
    title = Column(String(255), nullable=True)
    status = Column(String(32), default="ACTIVE")  # ACTIVE, RESOLVED, ESCALATED
    metadata_payload = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")
    metrics = relationship("ResolutionMetric", back_populates="conversation", uselist=False)


class Message(Base):
    """Stores individual message turns, tool calls, and grounded sources."""

    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(32), nullable=False)  # user, assistant, system, tool
    content = Column(Text, nullable=False)
    sources = Column(JSON, default=list)  # list of {title, url, score, excerpt}
    tool_calls = Column(JSON, default=list)  # list of {tool_name, args, result}
    latency_ms = Column(Integer, default=0)
    tokens_used = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")


class ClientProfile(Base):
    """Client account metadata and SLA status."""

    __tablename__ = "client_profiles"

    id = Column(String(64), primary_key=True)
    company_name = Column(String(255), nullable=False)
    tier = Column(String(32), default="ENTERPRISE")  # ENTERPRISE, PROFESSIONAL, STARTER
    sla_hours = Column(Integer, default=4)
    contact_email = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class QueryLog(Base):
    """Audit log of query intents, routing paths, and agent executions."""

    __tablename__ = "query_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), index=True)
    client_id = Column(String(64), index=True)
    query_text = Column(Text, nullable=False)
    detected_intent = Column(String(64))
    assigned_agent = Column(String(64))
    tools_invoked = Column(JSON, default=list)
    confidence_score = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)


class ResolutionMetric(Base):
    """Resolution outcome metrics used to measure manual effort reduction."""

    __tablename__ = "resolution_metrics"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), unique=True)
    automated_resolution = Column(Boolean, default=True)  # True = no human needed (45% reduction)
    human_escalated = Column(Boolean, default=False)
    turns_count = Column(Integer, default=1)
    resolution_time_seconds = Column(Float, default=0.0)
    feedback_score = Column(Integer, nullable=True)  # 1-5 rating
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="metrics")
