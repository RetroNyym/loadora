import os
import sys

if os.getenv('LOADORA_ALLOW_DEMO_SEED') != 'YES_I_UNDERSTAND':
    raise SystemExit('Demo seed kapalı. Sadece yerel testte LOADORA_ALLOW_DEMO_SEED=YES_I_UNDERSTAND ayarlayın.')
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models import User, Company, Load, Vehicle, Notification
from app.models.load import LoadStatus
from app.models.vehicle import VehicleStatus
from app.auth import get_password_hash

Base.metadata.create_all(bind=engine)
if not all(len(os.getenv(key, "")) >= 12 for key in ("LOADORA_DEMO_ADMIN_PASSWORD", "LOADORA_DEMO_USER_PASSWORD")):
    raise SystemExit("Demo şifreleri ortam değişkenlerinden (en az 12 karakter) verilmelidir.")

db = SessionLocal()

try:
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            email="admin@loadora.com",
            username="admin",
            hashed_password=get_password_hash(os.environ["LOADORA_DEMO_ADMIN_PASSWORD"]),
            full_name="LOADORA Admin",
            role="admin",
            is_active=True,
            is_verified=True,
            trust_score=100.0
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print("✓ Demo yönetici hesabı oluşturuldu")

    company = db.query(Company).filter(Company.name == "LOADORA Lojistik").first()
    if not company:
        company = Company(
            name="LOADORA Lojistik",
            tax_number="1234567890",
            city="İstanbul",
            phone="+90 212 555 0100",
            email="info@loadora.com",
            is_verified=True,
            is_sponsored=True,
            trust_score=95.0
        )
        db.add(company)
        db.commit()
        db.refresh(company)
        print("✓ Demo firma oluşturuldu")

    demo_user = db.query(User).filter(User.username == "demo").first()
    if not demo_user:
        demo_user = User(
            email="demo@loadora.com",
            username="demo",
            hashed_password=get_password_hash(os.environ["LOADORA_DEMO_USER_PASSWORD"]),
            full_name="Demo Kullanıcı",
            phone="+90 555 123 4567",
            role="user",
            is_active=True,
            is_verified=True,
            trust_score=75.0,
            company_id=company.id
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        print("✓ Demo kullanıcı hesabı oluşturuldu")

    if db.query(Load).count() == 0:
        loads_data = [
            {"title": "Tekstil Yükü", "from_city": "İstanbul", "to_city": "Ankara", "load_type": "Tekstil", "weight": 18, "vehicle_type": "Tır", "price": 22000, "loading_date": datetime.utcnow() + timedelta(days=2)},
            {"title": "Soğuk Zincir Gıda", "from_city": "İzmir", "to_city": "Gaziantep", "load_type": "Gıda", "weight": 22, "vehicle_type": "Frigorifik", "price": 35000, "loading_date": datetime.utcnow() + timedelta(days=1)},
            {"title": "Ev Mobilyası", "from_city": "Bursa", "to_city": "Antalya", "load_type": "Mobilya", "weight": 12, "vehicle_type": "Tır", "price": 18000, "loading_date": datetime.utcnow() + timedelta(days=3)},
            {"title": "Un ve Tahıl", "from_city": "Konya", "to_city": "İstanbul", "load_type": "Gıda", "weight": 25, "vehicle_type": "Tır", "price": 28000, "loading_date": datetime.utcnow()},
            {"title": "Demir Çelik", "from_city": "Ankara", "to_city": "İzmir", "load_type": "İnşaat", "weight": 30, "vehicle_type": "Lowbed", "price": 42000, "loading_date": datetime.utcnow() + timedelta(days=4)},
            {"title": "Karışık Kargo", "from_city": "Adana", "to_city": "Trabzon", "load_type": "Genel Kargo", "weight": 15, "vehicle_type": "Kamyon", "price": 32000, "loading_date": datetime.utcnow() + timedelta(days=5)},
            {"title": "Sıvı Kimyasal", "from_city": "Mersin", "to_city": "Konya", "load_type": "Kimyasal", "weight": 20, "vehicle_type": "Tanker", "price": 26000, "loading_date": datetime.utcnow() + timedelta(days=1)},
            {"title": "Fındık Yükü", "from_city": "Samsun", "to_city": "Bursa", "load_type": "Gıda", "weight": 18, "vehicle_type": "Tır", "price": 24000, "loading_date": datetime.utcnow() + timedelta(days=6)},
        ]

        for data in loads_data:
            load = Load(
                **data,
                user_id=demo_user.id,
                status=LoadStatus.active,
                source="demo"
            )
            db.add(load)
        db.commit()
        print(f"✓ {len(loads_data)} demo ilan oluşturuldu")

    if db.query(Vehicle).count() == 0:
        vehicles_data = [
            {"plate": "34 ABC 123", "vehicle_type": "Tır", "brand": "Mercedes", "model": "Actros", "capacity_ton": 25, "current_city": "İstanbul", "driver_name": "Ahmet Yılmaz", "driver_phone": "+90 555 111 2233"},
            {"plate": "06 DEF 456", "vehicle_type": "Kamyon", "brand": "Volvo", "model": "FH", "capacity_ton": 18, "current_city": "Ankara", "driver_name": "Mehmet Demir", "driver_phone": "+90 555 222 3344"},
            {"plate": "35 GHI 789", "vehicle_type": "Frigorifik", "brand": "Scania", "model": "R500", "capacity_ton": 22, "current_city": "İzmir", "has_refrigeration": True, "driver_name": "Ali Kaya", "driver_phone": "+90 555 333 4455"},
        ]

        for data in vehicles_data:
            vehicle = Vehicle(
                **data,
                user_id=demo_user.id,
                status=VehicleStatus.available
            )
            db.add(vehicle)
        db.commit()
        print(f"✓ {len(vehicles_data)} demo araç oluşturuldu")

    print("\n✓ Veritabanı başarıyla başlatıldı!")

finally:
    db.close()
