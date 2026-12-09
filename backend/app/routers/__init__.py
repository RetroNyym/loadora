from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def root():
    return {"message": "LOADORA API v1.0", "status": "online"}

@router.get("/health")
def health():
    return {"status": "healthy"}
