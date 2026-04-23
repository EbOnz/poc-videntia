from sqlalchemy import Column, Integer, String, Text, Date, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.core.database import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_date = Column(Date, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())

    media_files = relationship("MediaFile", back_populates="event", cascade="all, delete")

class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=True)
    file_path = Column(Text, nullable=False)
    file_type = Column(String(10), nullable=False) # 'photo' or 'video'
    file_metadata = Column(JSONB, nullable=True)
    storage_location = Column(Text, default="local")
    created_at = Column(DateTime, server_default=func.now())

    event = relationship("Event", back_populates="media_files")
    face_events = relationship("FaceEvent", back_populates="media_file", cascade="all, delete")

class FaceEvent(Base):
    __tablename__ = "face_events"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("media_files.id", ondelete="CASCADE"), nullable=False)
    embedding = Column(Vector(512), nullable=False)
    thumbnail_path = Column(Text, nullable=True)
    bounding_box = Column(JSONB, nullable=True)
    timestamp_sec = Column(Float, default=0.0)
    confidence_score = Column(Float, nullable=True)
    is_verified = Column(Boolean, nullable=True)
    detected_at = Column(DateTime, server_default=func.now())

    media_file = relationship("MediaFile", back_populates="face_events")

class SearchLog(Base):
    __tablename__ = "search_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), nullable=True)
    query_image_path = Column(Text, nullable=True)
    matched_face_id = Column(Integer, ForeignKey("face_events.id", ondelete="CASCADE"), nullable=True)
    similarity_score = Column(Float, nullable=True)
    feedback_status = Column(Boolean, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
