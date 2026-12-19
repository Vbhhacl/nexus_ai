
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.role import Role


DEFAULT_ROLES = {
    "admin": "Administrator with system management permissions",
    "member": "Standard user with workspace access",
}


def seed_default_roles(db: Session) -> None:
    for role_name, description in DEFAULT_ROLES.items():
        existing_role = db.scalar(
            select(Role).where(Role.name == role_name)
        )

        if existing_role is None:
            db.add(
                Role(
                    name=role_name,
                    description=description
                )
            )

    db.commit()
