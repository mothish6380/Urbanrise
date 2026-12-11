from sqlalchemy import Column, Integer, String
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    role = Column(String, default="guard")  # 'admin', 'guard'
    otp = Column(String, default=None)
    otp_expiry = Column(String, default=None)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}

class Block(Base):
    __tablename__ = "blocks"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    units = Column(Integer)
    status = Column(String)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "units": self.units, "status": self.status}

class House(Base):
    __tablename__ = "houses"
    id = Column(String, primary_key=True, index=True)
    block_id = Column(String, primary_key=True, index=True)
    floor = Column(String)
    owner = Column(String)
    type = Column(String)
    count = Column(Integer)
    agreement = Column(String)
    rent = Column(String)
    dues = Column(Integer)
    email = Column(String, default=None)
    phone = Column(String, default=None)

    def to_dict(self):
        return {
            "id": self.id,
            "block_id": self.block_id,
            "floor": self.floor,
            "owner": self.owner,
            "type": self.type,
            "count": self.count,
            "agreement": self.agreement,
            "rent": self.rent,
            "dues": self.dues,
            "email": self.email,
            "phone": self.phone
        }

class Staff(Base):
    __tablename__ = "staff"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    empId = Column(String, unique=True, index=True)
    passcode = Column(String)
    name = Column(String, index=True)
    role = Column(String)
    category = Column(String)
    inTime = Column(String, default="--")
    outTime = Column(String, default="--")
    dutyHours = Column(String, default="0.0 hrs")
    contact = Column(String)
    status = Column(String, default="Off Duty")
    avatar = Column(String)
    date = Column(String)

    def to_dict(self):
        return {"id": self.id, "empId": self.empId, "passcode": self.passcode, "name": self.name, "role": self.role, "category": self.category, "inTime": self.inTime, "outTime": self.outTime, "dutyHours": self.dutyHours, "contact": self.contact, "status": self.status, "avatar": self.avatar, "date": self.date}

class GuestPass(Base):
    __tablename__ = "guest_passes"
    id = Column(String, primary_key=True, index=True)
    guest = Column(String)
    email = Column(String)
    phone = Column(String)
    unit = Column(String)
    owner = Column(String)
    from_loc = Column(String)
    gate = Column(String)
    entryTime = Column(String)
    validDate = Column(String)
    code = Column(String)
    status = Column(String)
    photo = Column(String)

    def to_dict(self):
        return {"id": self.id, "guest": self.guest, "email": self.email, "phone": self.phone, "unit": self.unit, "owner": self.owner, "from_loc": self.from_loc, "gate": self.gate, "entryTime": self.entryTime, "validDate": self.validDate, "code": self.code, "status": self.status, "photo": self.photo}

class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    email = Column(String)
    apartment_number = Column(String)
    category = Column(String)
    complaint_description = Column(String)
    status = Column(String, default="Pending")
    created_at = Column(String)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "apartment_number": self.apartment_number, "category": self.category, "complaint_description": self.complaint_description, "status": self.status, "created_at": self.created_at}
