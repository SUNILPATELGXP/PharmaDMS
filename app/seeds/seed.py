from sqlalchemy import select

from app.database.db import SessionLocal
from app.models import Role, Department, User
from app.core.security import hash_password


def seed_roles(db):
    roles = [
        {"name": "Admin", "description": "System Administrator"},
        {"name": "Initiator", "description": "Document Creator"},
        {"name": "HOD", "description": "Head of Department"},
        {"name": "QA", "description": "Quality Assurance"},
    ]

    for role_data in roles:
        existing_role = db.scalar(
            select(Role).where(Role.name == role_data["name"])
        )

        if not existing_role:
            db.add(Role(**role_data))

    db.flush()


def seed_departments(db):
    departments = [
        "Quality Assurance",
        "Quality Control",
        "Production",
        "Research & Development",
        "Human Resources",
    ]

    for department_name in departments:
        existing_department = db.scalar(
            select(Department).where(
                Department.name == department_name
            )
        )

        if not existing_department:
            db.add(Department(name=department_name))

    db.flush()


def seed_admin(db):
    admin_email = "admin@pharmadms.com"

    existing_admin = db.scalar(
        select(User).where(User.email == admin_email)
    )

    if existing_admin:
        print("Admin already exists.")
        return

    admin_role = db.scalar(
        select(Role).where(Role.name == "Admin")
    )

    admin = User(
        name="System Admin",
        email=admin_email,
        hashed_password=hash_password("ChangeMe@123"),
        role_id=admin_role.id,
        department_id=None,
        is_active=True,
    )

    db.add(admin)


def run_seed():
    db = SessionLocal()

    try:
        seed_roles(db)
        seed_departments(db)
        seed_admin(db)

        db.commit()

        print("Database seeding completed successfully!")

    except Exception as error:
        db.rollback()
        print(f"Seeding failed: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    run_seed()