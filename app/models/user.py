from sqlalchemy import String, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base

class User(Base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String(100), nullable=False)
    email : Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    hashed_password : Mapped[str] = mapped_column(String(255), nullable=False)
    role_id : Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    department_id : Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True)
    is_active : Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    roles: Mapped["Role"] = relationship(back_populates="users")

    departments: Mapped["Department | None"] = relationship(back_populates="users")

    # Compatibility aliases used by a few existing service modules.
    @property
    def role(self):
        return self.roles

    @property
    def department(self):
        return self.departments
