from sqlalchemy import Column, String

from app.database import Base


class ImportReceipt(Base):
    __tablename__ = "import_receipts"

    source = Column(String(40), primary_key=True)
    external_id = Column(String(120), primary_key=True)
