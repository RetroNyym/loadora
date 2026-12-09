from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Company, User
from app.security import limit_auth_attempts
from app.schemas.auth import LoginRequest, RegisterRequest, Token, UserResponse
from app.auth import verify_password, get_password_hash, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(request: RegisterRequest, http_request: Request, db: Session = Depends(get_db)):
    limit_auth_attempts(http_request, "register", 10)
    if len(request.password.encode("utf-8")) > 72:
        raise HTTPException(status_code=422, detail="Şifre en fazla 72 UTF-8 baytı içerebilir")
    if request.role not in ("user", "company"):
        raise HTTPException(status_code=422, detail="Geçersiz hesap türü")
    existing = db.query(User).filter((User.email == request.email) | (User.username == request.username)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email veya kullanıcı adı zaten kullanılıyor")

    user = User(
        email=request.email,
        username=request.username,
        hashed_password=get_password_hash(request.password),
        full_name=request.full_name,
        phone=request.phone,
        role=request.role
    )
    if request.role == "company":
        user.company = Company(name=(request.company_name or "").strip() or request.username)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Hesap oluşturulamadı") from error
    db.refresh(user)
    return user

@router.post("/login", response_model=Token)
def login(request: LoginRequest, http_request: Request, db: Session = Depends(get_db)):
    limit_auth_attempts(http_request, "login", 20)
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Geçersiz email veya şifre")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Hesap devre dışı")

    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
