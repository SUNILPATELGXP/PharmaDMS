from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class Document(Base):
    __tablename__ = "documents"

    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    title : Mapped[str] = mapped_column(String(200), nullable=False)
    document_number : Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description : Mapped[str | None] = mapped_column(Text, nullable=True)
    document_type : Mapped[str] = mapped_column(String(50), nullable=False)
    status : Mapped[str] = mapped_column(String(50), default="Draft", nullable=False)
    created_by : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    current_version : Mapped[int] = mapped_column(default=1, nullable=False)
    versions : Mapped[list["DocumentVersion"]] = relationship(back_populates="document")
    attachments : Mapped[list["DocumentAttachment"]] = relationship(back_populates="document")
    comments : Mapped[list["DocumentComment"]] = relationship(back_populates="document")
    workflows : Mapped[list["DocumentWorkflow"]] = relationship(back_populates="document")

