from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Bid, Load
from app.models.bid import BidStatus
from app.schemas.bid import BidCreate, BidResponse
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/bids", tags=["bids"])

@router.post("/", response_model=BidResponse)
def create_bid(
    bid: BidCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == bid.load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    if load.status != "active":
        raise HTTPException(status_code=400, detail="Bu ilan artık aktif değil")

    new_bid = Bid(
        **bid.model_dump(),
        user_id=current_user.id,
        status=BidStatus.pending
    )
    db.add(new_bid)
    db.commit()
    db.refresh(new_bid)
    return new_bid

@router.get("/load/{load_id}", response_model=list[BidResponse])
def get_load_bids(
    load_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    if load.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Sadece ilan sahibi teklifleri görebilir")

    bids = db.query(Bid).filter(Bid.load_id == load_id).all()
    return bids

@router.put("/{bid_id}/accept")
def accept_bid(
    bid_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not bid:
        raise HTTPException(status_code=404, detail="Teklif bulunamadı")

    load = db.query(Load).filter(Load.id == bid.load_id).first()
    if load.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Sadece ilan sahibi teklifi kabul edebilir")

    bid.status = BidStatus.accepted
    load.status = "matched"
    db.commit()
    return {"message": "Teklif kabul edildi"}

@router.put("/{bid_id}/reject")
def reject_bid(
    bid_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not bid:
        raise HTTPException(status_code=404, detail="Teklif bulunamadı")

    load = db.query(Load).filter(Load.id == bid.load_id).first()
    if load.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Sadece ilan sahibi teklifi reddedebilir")

    bid.status = BidStatus.rejected
    db.commit()
    return {"message": "Teklif reddedildi"}
