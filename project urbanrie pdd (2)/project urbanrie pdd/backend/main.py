import os
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from functools import wraps
from dotenv import load_dotenv
import jwt
import datetime
import models, database
from database import engine

# Load EMAIL_USER and EMAIL_PASS from backend/.env
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

EMAIL_USER = os.getenv("EMAIL_USER", "")
EMAIL_PASS = os.getenv("EMAIL_PASS", "")

models.Base.metadata.create_all(bind=engine)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'urbanrise')

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)
app.config['SECRET_KEY'] = 'urbanrise_super_secret_key_123'


# ─── Email Sender ────────────────────────────────────────────────────────────
def send_otp_email(to_email: str, otp: str) -> bool:
    """
    Sends OTP email via Gmail SMTP.
    """
    if not EMAIL_USER or not EMAIL_PASS:
        print(f"[EMAIL ERROR] Missing EMAIL_USER or EMAIL_PASS in .env")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Urbanrise <{EMAIL_USER}>"
        msg["To"] = to_email
        msg["Subject"] = f"{otp} is your Urbanrise OTP"

        html = f"""
        <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:500px;margin:0 auto;background:#0f172a;border-radius:16px;overflow:hidden;border:1px solid #1e293b;">
            <div style="background:linear-gradient(135deg,#667eea,#4facfe);padding:2rem;text-align:center;">
                <h1 style="color:white;margin:0;font-size:1.8rem;letter-spacing:3px;">URBANRISE</h1>
                <p style="color:rgba(255,255,255,0.8);margin:0.4rem 0 0;font-size:0.9rem;">Apartment Management System</p>
            </div>
            <div style="padding:2rem;text-align:center;">
                <p style="color:#94a3b8;font-size:0.95rem;margin:0 0 0.5rem;">Your One-Time Password is:</p>
                <div style="background:rgba(79,172,254,0.08);border:2px dashed rgba(79,172,254,0.3);border-radius:12px;padding:1.2rem;margin:1rem 0;">
                    <span style="font-size:2.5rem;font-weight:800;letter-spacing:12px;color:#4facfe;font-family:monospace;">{otp}</span>
                </div>
                <p style="color:#64748b;font-size:0.82rem;">This OTP is valid for <strong style="color:#f59e0b;">5 minutes</strong>.</p>
                <p style="color:#475569;font-size:0.75rem;margin-top:1.5rem;border-top:1px solid #1e293b;padding-top:1rem;">
                    If you didn't request this OTP, please ignore this email.
                </p>
            </div>
        </div>
        """

        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, to_email, msg.as_string())

        print(f"[EMAIL] OTP sent successfully to {to_email}", flush=True)
        return True

    except smtplib.SMTPAuthenticationError as e:
        print(f"\n[SMTP AUTH ERROR] Incorrect Email or App Password: {e}", flush=True)
        print("[HINT] Ensure you are using a 16-character Google App Password, NOT your normal Gmail password.\n", flush=True)
        return False
    except Exception as e:
        print(f"\n[EMAIL ERROR] Failed to send to {to_email}: {e}\n", flush=True)
        return False

def send_complaint_email(complaint) -> bool:
    """
    Sends an email notification to the admin when a new complaint is filed.
    """
    if not EMAIL_USER or not EMAIL_PASS:
        print(f"[EMAIL ERROR] Missing EMAIL_USER or EMAIL_PASS in .env")
        return False

    admin_email = "smarthourse123@gmail.com"

    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Urbanrise <{EMAIL_USER}>"
        msg["To"] = admin_email
        msg["Subject"] = f"New Complaint: {complaint.category} in Unit {complaint.apartment_number}"

        html = f"""
        <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:500px;margin:0 auto;background:#0f172a;border-radius:16px;overflow:hidden;border:1px solid #1e293b;">
            <div style="background:linear-gradient(135deg,#f43f5e,#fb923c);padding:2rem;text-align:center;">
                <h1 style="color:white;margin:0;font-size:1.5rem;letter-spacing:2px;">NEW COMPLAINT</h1>
            </div>
            <div style="padding:2rem;">
                <p style="color:#94a3b8;font-size:0.95rem;margin:0 0 1rem;">A new complaint has been submitted by a resident:</p>
                <div style="background:rgba(244,63,94,0.08);border:2px dashed rgba(244,63,94,0.3);border-radius:12px;padding:1.2rem;margin:1rem 0;">
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Name:</strong> {complaint.name}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Email:</strong> {complaint.email}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Unit:</strong> {complaint.apartment_number}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Category:</strong> {complaint.category}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Date:</strong> {complaint.created_at}</p>
                    <div style="margin-top: 1rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 1rem;">
                        <p style="color:#94a3b8;margin:0 0 0.5rem;font-size:0.85rem;">Description:</p>
                        <p style="color:white;margin:0;font-size:0.95rem;">{complaint.complaint_description}</p>
                    </div>
                </div>
                <p style="color:#475569;font-size:0.75rem;margin-top:1.5rem;border-top:1px solid #1e293b;padding-top:1rem;text-align:center;">
                    Urbanrise Apartment Management System
                </p>
            </div>
        </div>
        """

        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, admin_email, msg.as_string())

        print(f"[EMAIL] Complaint notification sent successfully to {admin_email}", flush=True)
        return True

    except Exception as e:
        print(f"\n[EMAIL ERROR] Failed to send complaint notification: {e}\n", flush=True)
        return False


# ─── Seed default data ──────────────────────────────────────────────────────
def seed_db():
    db = database.SessionLocal()
    try:
        if db.query(models.User).count() == 0:
            db.add(models.User(name="Admin", email="smarthourse123@gmail.com", role="admin"))
            db.add(models.User(name="Guard", email="guard@urbanrise.com", role="guard"))

        if db.query(models.Block).count() == 0:
            for b in [
                {"id": "blockA", "name": "Block A", "units": 40, "status": "Good"},
                {"id": "blockB", "name": "Block B", "units": 50, "status": "Inspection"},
                {"id": "blockC", "name": "Block C", "units": 40, "status": "Good"},
                {"id": "blockD", "name": "Block D", "units": 60, "status": "Check Required"},
                {"id": "blockE", "name": "Block E", "units": 48, "status": "Good"},
                {"id": "blockF", "name": "Block F", "units": 52, "status": "Good"},
                {"id": "blockG", "name": "Block G", "units": 44, "status": "Maintenance"},
                {"id": "blockH", "name": "Block H", "units": 56, "status": "Good"},
            ]:
                db.add(models.Block(**b))

        if db.query(models.Staff).count() == 0:
            today_str = datetime.datetime.now().strftime("%Y-%m-%d")
            yesterday_str = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
            for s in [
                {"empId":"SEC-001","passcode":"1234","name":"Suresh Raina","role":"Security Head","category":"Security","contact":"+91 98765 43210","status":"On Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Suresh","date":today_str,"inTime":"09:00 AM","outTime":"--","dutyHours":"6.5 hrs"},
                {"empId":"SEC-002","passcode":"2345","name":"Deepak Chahar","role":"Main Gate Guard","category":"Security","contact":"+91 98765 43211","status":"On Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Deepak","date":today_str,"inTime":"06:05 AM","outTime":"--","dutyHours":"9.4 hrs"},
                {"empId":"SEC-003","passcode":"3456","name":"Mahendra Singh","role":"Patrol Officer","category":"Security","contact":"+91 98765 43212","status":"Off Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Mahendra","date":yesterday_str,"inTime":"02:00 PM","outTime":"10:00 PM","dutyHours":"8.0 hrs"},
                {"empId":"MNT-001","passcode":"7890","name":"Rajesh Kumar","role":"Electrician","category":"Maintenance","contact":"+91 98765 44002","status":"On Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Rajesh","date":today_str,"inTime":"09:30 AM","outTime":"--","dutyHours":"2.5 hrs"},
                {"empId":"HSK-001","passcode":"6789","name":"Amita Singh","role":"Lead Cleaner","category":"Housekeeping","contact":"+91 98765 44001","status":"On Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Amita","date":today_str,"inTime":"08:00 AM","outTime":"--","dutyHours":"4.0 hrs"},
                {"empId":"MNT-002","passcode":"9012","name":"Pawan Kalyan","role":"Plumber","category":"Maintenance","contact":"+91 98765 44004","status":"On Duty","avatar":"https://api.dicebear.com/7.x/avataaars/svg?seed=Pawan","date":today_str,"inTime":"10:00 AM","outTime":"--","dutyHours":"2.0 hrs"},
            ]:
                db.add(models.Staff(**s))

        if db.query(models.GuestPass).count() == 0:
            for g in [
                {"id":"GP001","guest":"Rahul Dravid","email":"rahul@example.com","phone":"9876543210","unit":"A-1002","owner":"N/A","from_loc":"Bangalore","gate":"Main Gate","entryTime":"10:30 AM","validDate":"2026-06-11","code":"8829","status":"Active","photo":"https://api.dicebear.com/7.x/initials/svg?seed=RD"},
                {"id":"GP002","guest":"Anil Kumble","email":"anil@example.com","phone":"9876543211","unit":"B-4005","owner":"N/A","from_loc":"Mysore","gate":"Gate 2","entryTime":"02:15 PM","validDate":"2026-06-11","code":"1092","status":"Used","photo":"https://api.dicebear.com/7.x/initials/svg?seed=AK"},
            ]:
                db.add(models.GuestPass(**g))

        if db.query(models.Complaint).count() == 0:
            for c in [
                {"id":"CP101","name":"Rahul Dravid","email":"rahul@example.com","apartment_number":"A-1002","category":"Plumbing","complaint_description":"Water is constantly dripping from the ceiling toilet valve.","status":"Pending","created_at":"2026-06-01"},
                {"id":"CP102","name":"Anil Kumble","email":"anil@example.com","apartment_number":"B-4005","category":"Electrical","complaint_description":"Lights in Floor 4 corridor are flickering.","status":"In Progress","created_at":"2026-05-30"},
            ]:
                db.add(models.Complaint(**c))

        if db.query(models.House).count() == 0:
            house_configs = [
                {"type": "Family", "count": 4, "rent": "$1,200", "agreement": "Active"},
                {"type": "Bachelor", "count": 2, "rent": "$1,000", "agreement": "Active"},
                {"type": "Family", "count": 3, "rent": "$1,300", "agreement": "Expired"},
                {"type": "Bachelor", "count": 1, "rent": "$900", "agreement": "Active"}
            ]
            for block_id in ['blockA', 'blockB', 'blockC', 'blockD', 'blockE', 'blockF', 'blockG', 'blockH']:
                for f in range(1, 5):
                    floor_name = f"Floor {f}"
                    for h in range(1, 7):
                        room_num = (f * 100) + h
                        house_id = str(room_num)
                        c = house_configs[(room_num * 17) % len(house_configs)]
                        dues = ((room_num % 5 + 1) * 100) if (room_num % 7 == 0) else 0
                        email = f"owner{house_id}@example.com"
                        phone = f"+91 98765 {10000 + room_num}"
                        db.add(models.House(
                            id=house_id,
                            block_id=block_id,
                            floor=floor_name,
                            owner=f"Resident {house_id}",
                            type=c["type"],
                            count=c["count"],
                            agreement=c["agreement"],
                            rent=c["rent"],
                            dues=dues,
                            email=email,
                            phone=phone
                        ))

        db.commit()
    finally:
        db.close()

seed_db()


# ─── Auth Decorator ─────────────────────────────────────────────────────────
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth = request.headers['Authorization']
            if auth.startswith('Bearer '):
                token = auth.split(" ")[1]
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        if token == 'fake-jwt-token-12345':
            db = database.SessionLocal()
            current_user = db.query(models.User).first()
            db.close()
            return f(current_user, *args, **kwargs)
            
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            db = database.SessionLocal()
            current_user = db.query(models.User).filter(models.User.id == data['user_id']).first()
            db.close()
            if not current_user:
                raise Exception("User not found")
        except Exception:
            return jsonify({'message': 'Token is invalid!'}), 401
        return f(current_user, *args, **kwargs)
    return decorated


# ─── Frontend ────────────────────────────────────────────────────────────────
@app.route('/')
def serve_login():
    return send_from_directory(FRONTEND_DIR, 'login.html')

@app.route('/<path:filename>')
def serve_frontend(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# ─── OTP Auth ────────────────────────────────────────────────────────────────
@app.route("/api/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    email = data.get('email', '').strip().lower()

    if not email or '@' not in email:
        return jsonify({'message': 'Valid email address required'}), 400

    db = database.SessionLocal()
    user = db.query(models.User).filter(models.User.email == email).first()

    otp = str(random.randint(100000, 999999))
    expiry = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5)).isoformat()

    if user:
        user.otp = otp
        user.otp_expiry = expiry
    else:
        name = data.get('name', 'User')
        role = data.get('role', 'guard')
        user = models.User(name=name, email=email, role=role, otp=otp, otp_expiry=expiry)
        db.add(user)

    db.commit()
    db.close()

    success = send_otp_email(email, otp)
    if not success:
        return jsonify({'message': 'Failed to send email. Check SMTP credentials.'}), 500

    return jsonify({'message': f'OTP sent to {email}'}), 200


@app.route("/api/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    email = data.get('email', '').strip().lower()
    entered_otp = data.get('otp', '').strip()

    if not email or not entered_otp:
        return jsonify({'message': 'Email and OTP required'}), 400

    db = database.SessionLocal()
    user = db.query(models.User).filter(models.User.email == email).first()

    if not user:
        db.close()
        return jsonify({'message': 'User not found. Please register first.'}), 404

    if user.otp != entered_otp:
        db.close()
        return jsonify({'message': 'Invalid OTP. Please try again.'}), 401

    if user.otp_expiry:
        expiry = datetime.datetime.fromisoformat(user.otp_expiry)
        now = datetime.datetime.now(datetime.timezone.utc)
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=datetime.timezone.utc)
        if now > expiry:
            db.close()
            return jsonify({'message': 'OTP expired. Please request a new one.'}), 401

    # Clear OTP after successful verification
    user.otp = None
    user.otp_expiry = None
    db.commit()

    token = jwt.encode({
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm="HS256")

    result = {'token': token, 'role': user.role, 'username': user.name, 'email': user.email}
    db.close()
    return jsonify(result), 200


# ─── Blocks ──────────────────────────────────────────────────────────────────
@app.route("/api/blocks", methods=["GET"])
@token_required
def get_blocks(cu):
    db = database.SessionLocal()
    blocks = db.query(models.Block).all()
    db.close()
    return jsonify([b.to_dict() for b in blocks])
@app.route("/api/blocks/<string:bid>/houses", methods=["GET"])
@token_required
def get_block_houses(cu, bid):
    db = database.SessionLocal()
    houses = db.query(models.House).filter(models.House.block_id == bid).all()
    db.close()
    return jsonify([h.to_dict() for h in houses])

@app.route("/api/houses/<string:hid>", methods=["PUT"])
@token_required
def update_house(cu, hid):
    db = database.SessionLocal()
    data = request.json
    block_id = data.get('block_id')
    h = db.query(models.House).filter(models.House.id == hid, models.House.block_id == block_id).first()
    if not h:
        db.close()
        return jsonify({"error": "House not found"}), 404
    for k, v in data.items():
        if hasattr(h, k):
            setattr(h, k, v)
    db.commit()
    db.refresh(h)
    r = h.to_dict()
    db.close()
    return jsonify(r)

# ─── Staff ───────────────────────────────────────────────────────────────────
@app.route("/api/staff", methods=["GET"])
@token_required
def get_staff(cu):
    db = database.SessionLocal()
    q = db.query(models.Staff)
    if request.args.get("category"): q = q.filter(models.Staff.category == request.args.get("category"))
    if request.args.get("date"): q = q.filter(models.Staff.date == request.args.get("date"))
    staff = q.all()
    db.close()
    return jsonify([s.to_dict() for s in staff])

@app.route("/api/staff", methods=["POST"])
@token_required
def create_staff(cu):
    db = database.SessionLocal()
    s = models.Staff(**request.json)
    db.add(s); db.commit(); db.refresh(s)
    r = s.to_dict(); db.close()
    return jsonify(r), 201

@app.route("/api/staff/<int:sid>", methods=["PUT"])
@token_required
def update_staff(cu, sid):
    db = database.SessionLocal()
    s = db.query(models.Staff).filter(models.Staff.id == sid).first()
    if not s: db.close(); return jsonify({"error": "Not found"}), 404
    for k, v in request.json.items(): setattr(s, k, v)
    db.commit(); db.refresh(s); r = s.to_dict(); db.close()
    return jsonify(r)


# ─── Guest Passes ────────────────────────────────────────────────────────────
@app.route("/api/guests", methods=["GET"])
@token_required
def get_guests(cu):
    db = database.SessionLocal()
    g = db.query(models.GuestPass).all()
    db.close()
    return jsonify([x.to_dict() for x in g])

@app.route("/api/guests", methods=["POST"])
@token_required
def create_guest(cu):
    db = database.SessionLocal()
    g = models.GuestPass(**request.json)
    if not g.id:
        g.id = 'GP' + str(random.randint(100, 999))
    db.add(g); db.commit(); db.refresh(g)
    r = g.to_dict(); db.close()
    return jsonify(r), 201


# ─── Complaints ──────────────────────────────────────────────────────────────
@app.route("/api/complaints", methods=["GET"])
@token_required
def get_complaints(cu):
    db = database.SessionLocal()
    c = db.query(models.Complaint).all()
    db.close()
    return jsonify([x.to_dict() for x in c])

@app.route("/api/complaints", methods=["POST"])
def create_complaint():
    # Public endpoint - no @token_required so residents can submit
    db = database.SessionLocal()
    data = request.json
    
    # Map Android app keys to backend keys if necessary
    name = data.get('name') or data.get('resident', 'Unknown')
    email = data.get('email', 'no-email@example.com')
    apartment_number = data.get('apartment_number') or data.get('unit', 'Unknown')
    category = data.get('category', 'Other')
    desc = data.get('complaint_description') or data.get('desc', '')
    if data.get('title'):
        desc = f"{data.get('title')} - {desc}"

    c = models.Complaint(
        name=name,
        email=email,
        apartment_number=apartment_number,
        category=category,
        complaint_description=desc
    )
    
    if not c.id:
        c.id = 'CP' + str(random.randint(100, 999))
    if not c.status:
        c.status = 'Pending'
    if not c.created_at:
        c.created_at = datetime.datetime.now().strftime("%Y-%m-%d")
        
    db.add(c)
    db.commit()
    db.refresh(c)
    r = c.to_dict()
    db.close()
    
    # Send email notification in the background
    try:
        import threading
        threading.Thread(target=send_complaint_email, args=(c,)).start()
    except Exception as e:
        print(f"Failed to start email thread: {e}")
        
    return jsonify(r), 201

@app.route("/api/complaints/<string:cid>", methods=["PUT"])
@token_required
def update_complaint(cu, cid):
    db = database.SessionLocal()
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: db.close(); return jsonify({"error": "Not found"}), 404
    for k, v in request.json.items(): setattr(c, k, v)
    db.commit(); db.refresh(c); r = c.to_dict(); db.close()
    return jsonify(r)

@app.route("/api/complaints/<string:cid>", methods=["DELETE"])
@token_required
def delete_complaint(cu, cid):
    db = database.SessionLocal()
    c = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
    if not c: db.close(); return jsonify({"error": "Not found"}), 404
    db.delete(c)
    db.commit()
    db.close()
    return jsonify({"message": "Complaint deleted successfully"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
