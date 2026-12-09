"""Create the first administrator from the operator's terminal."""
import argparse
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from app.auth import get_password_hash
from app.database import SessionLocal
from app.models import User
from app.schemas.auth import RegisterRequest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--email", required=True)
    parser.add_argument("--username", required=True)
    args = parser.parse_args()
    password = getpass("Administrator password: ")
    if password != getpass("Repeat password: "):
        parser.error("Passwords do not match")
    if len(password.encode("utf-8")) > 72:
        parser.error("Password must use no more than 72 UTF-8 bytes")
    try:
        request = RegisterRequest(email=args.email, username=args.username, password=password)
    except ValidationError:
        parser.error("Invalid email, username, or password")
    try:
        with SessionLocal.begin() as db:
            exists = db.query(User.id).filter(or_(User.email == request.email, User.username == request.username)).first()
            if exists:
                parser.error("An account already uses that email or username")
            db.add(User(
                email=request.email,
                username=request.username,
                hashed_password=get_password_hash(request.password),
                role="admin",
            ))
    except IntegrityError:
        parser.error("An account already uses that email or username")
    print("Administrator created.")


if __name__ == "__main__":
    main()
