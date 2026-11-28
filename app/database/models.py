from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
)
from sqlalchemy import Boolean
from sqlalchemy import DateTime
from datetime import datetime
from sqlalchemy.orm import relationship
from app.database.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)

    title = Column(String, nullable=False)

    version = Column(String, default="v1")

    sections = relationship(
        "Section",
        back_populates="document",
        cascade="all, delete"
    )


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True)

    document_id = Column(
        Integer,
        ForeignKey("documents.id")
    )

    parent_id = Column(
        Integer,
        ForeignKey("sections.id"),
        nullable=True,
    )

    title = Column(String)

    content = Column(Text)

    page = Column(Integer)

    level = Column(Integer)

    semantic_id = Column(String)

    content_hash = Column(String)

    document = relationship(
        "Document",
        back_populates="sections"
    )

    parent = relationship(
        "Section",
        remote_side=[id]
    )


class GeneratedTestCase(Base):
    __tablename__ = "generated_testcases"

    id = Column(Integer, primary_key=True)

    section_id = Column(
        Integer,
        ForeignKey("sections.id"),
        nullable=False,
    )

    test_case = Column(Text, nullable=False)

    llm_model = Column(String, default="gemini-flash-latest")

    created_at = Column(DateTime, default=datetime.utcnow)

    stale = Column(Boolean, default=False)

class RequirementReview(Base):
    """AI review of one requirement: is it testable, and a better version."""

    __tablename__ = "requirement_reviews"

    id = Column(Integer, primary_key=True)

    section_id = Column(
        Integer,
        ForeignKey("sections.id"),
        nullable=False,
    )

    testable = Column(Boolean)

    problems = Column(Text)          # JSON list of short reasons

    suggested_rewrite = Column(Text)

    llm_model = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)
