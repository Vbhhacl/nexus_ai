
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.db.models.user import User
from app.db.models.role import Role
from app.schemas.auth import UserRegister, UserLogin


def register_user(db: Session, user_data: UserRegister) -> User:

    # Check whether email already exists
    existing_email = db.scalar(
        select(User).where(User.email == user_data.email)
    )

    if existing_email:
        raise ValueError("Email is already registered")

    # Check whether username already exists
    existing_username = db.scalar(
        select(User).where(User.username == user_data.username)
    )

    if existing_username:
        raise ValueError("Username is already taken")

    # Fetch default member role
    member_role = db.scalar(
        select(Role).where(Role.name == "member")
    )

    if member_role is None:
        raise ValueError("Default member role has not been configured")

    # Create new user
    new_user = User(
        email=str(user_data.email),
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
    )

    # Assign default member role
    new_user.roles.append(member_role)

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email or username is already registered")

    return new_user


def authenticate_user(
    db: Session,
    user_data: UserLogin,
) -> User | None:
    """Authenticate a user using email and password."""

    user = db.scalar(
        select(User).where(User.email == str(user_data.email))
    )

    if not user:
        return None

    if not verify_password(
        user_data.password,
        user.hashed_password,
    ):
        return None

    if not user.is_active:
        return None

    return user
