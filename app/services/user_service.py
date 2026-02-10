from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.core.security import get_password_hash
from app.services.exceptions import BusinessLogicError


def create_user(
    db: Session,
    name: str,
    email: str,
    password: str,
    role: UserRole = UserRole.STUDENT
) -> User:

    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise BusinessLogicError("Email already registered")

    hashed_password = get_password_hash(password)

    db_user = User(
        name=name,
        email=email,
        hashed_password=hashed_password,
        role=role,
        is_active=True
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except IntegrityError:
        db.rollback()
        raise BusinessLogicError("Email already registered")

    return db_user


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()