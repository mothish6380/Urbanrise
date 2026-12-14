import os
import random
import re
import secrets
import smtplib
import uuid
from html import escape
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, jsonify, request, send_from_directory
import click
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
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

models.Base.metadata.create_all(bind=engine)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'urbanrise')

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)
secret_key = os.getenv("SECRET_KEY")
if not secret_key:
    if os.getenv("APP_ENV", "development").lower() == "production":
        raise RuntimeError("SECRET_KEY must be configured in production.")
    secret_key = secrets.token_urlsafe(32)
app.config["SECRET_KEY"] = secret_key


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
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Name:</strong> {escape(complaint.name or "")}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Email:</strong> {escape(complaint.email or "")}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Unit:</strong> {escape(complaint.apartment_number or "")}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Category:</strong> {escape(complaint.category or "")}</p>
                    <p style="color:#e2e8f0;margin:0 0 0.5rem;"><strong>Date:</strong> {escape(complaint.created_at or "")}</p>
                    <div style="margin-top: 1rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 1rem;">
                        <p style="color:#94a3b8;margin:0 0 0.5rem;font-size:0.85rem;">Description:</p>
                        <p style="color:white;margin:0;font-size:0.95rem;">{escape(complaint.complaint_description or "")}</p>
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

if os.getenv("SEED_DEMO_DATA", "").lower() in {"1", "true", "yes"}:
    seed_db()


# ─── Auth Decorator ─────────────────────────────────────────────────────────
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        scheme, separator, token = auth.partition(" ")
        if scheme.lower() != "bearer" or not separator or not token.strip():
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            data = jwt.decode(token.strip(), app.config["SECRET_KEY"], algorithms=["HS256"])
            user_id = data.get("user_id")
            if type(user_id) is not int:
                raise jwt.InvalidTokenError("Missing user id")
            db = database.SessionLocal()
            try:
                current_user = db.query(models.User).filter(models.User.id == user_id).first()
            finally:
                db.close()
            if current_user is None:
                raise jwt.InvalidTokenError("User not found")
        except (jwt.InvalidTokenError, TypeError, ValueError):
            return jsonify({'message': 'Token is invalid!'}), 401
        return f(current_user, *args, **kwargs)
    return decorated


def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(current_user, *args, **kwargs):
            if current_user.role not in roles:
                return jsonify({"message": "You do not have permission to access this resource."}), 403
            return f(current_user, *args, **kwargs)
        return decorated
    return decorator


def request_json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


@app.cli.command("create-admin")
@click.option("--email", required=True)
@click.option("--name", required=True)
def create_admin_account(email, name):
    email = email.strip().lower()
    name = name.strip()
    if not EMAIL_PATTERN.fullmatch(email) or not name:
        raise click.ClickException("A valid email address and non-empty name are required.")

    db = database.SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.email.ilike(email)).first()
        if existing is not None:
            raise click.ClickException("An account already exists for that email.")
        admin = models.User(name=name, email=email, role="admin")
        db.add(admin)
        db.commit()
    finally:
        db.close()
    click.echo("Administrator account created; sign-in uses email OTP.")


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
    data = request_json_object()
    if data is None:
        return jsonify({"message": "A JSON object is required."}), 400
    raw_email = data.get("email")
    email = raw_email.strip().lower() if isinstance(raw_email, str) else ""

    if not EMAIL_PATTERN.fullmatch(email):
        return jsonify({'message': 'Valid email address required'}), 400

    db = database.SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.email.ilike(email)).first()
        if user is None:
            if data.get("role", "resident") != "resident":
                return jsonify({"message": "Only resident accounts can self-register."}), 403
            name = data.get("name")
            if not isinstance(name, str) or not name.strip():
                return jsonify({"message": "Name is required to register."}), 400
            user = models.User(name=name.strip(), email=email, role="resident")
            db.add(user)

        otp = str(secrets.randbelow(900000) + 100000)
        expiry = (
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5)
        ).isoformat()
        user.otp = otp
        user.otp_expiry = expiry
        db.commit()
    finally:
        db.close()

    success = send_otp_email(email, otp)
    if not success:
        db = database.SessionLocal()
        try:
            user = db.query(models.User).filter(models.User.email.ilike(email)).first()
            if user is not None and user.otp == otp:
                user.otp = None
                user.otp_expiry = None
                db.commit()
        finally:
            db.close()
        return jsonify({'message': 'Failed to send email. Check SMTP credentials.'}), 500

    return jsonify({'message': 'OTP sent.'}), 200


@app.route("/api/verify-otp", methods=["POST"])
def verify_otp():
    data = request_json_object()
    if data is None:
        return jsonify({"message": "A JSON object is required."}), 400
    raw_email = data.get("email")
    raw_otp = data.get("otp")
    email = raw_email.strip().lower() if isinstance(raw_email, str) else ""
    entered_otp = raw_otp.strip() if isinstance(raw_otp, str) else ""

    if not EMAIL_PATTERN.fullmatch(email) or not entered_otp:
        return jsonify({'message': 'Email and OTP required'}), 400

    db = database.SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.email.ilike(email)).first()
        if user is None:
            return jsonify({'message': 'User not found. Please register first.'}), 404

        if not user.otp or not secrets.compare_digest(user.otp, entered_otp):
            return jsonify({'message': 'Invalid OTP. Please try again.'}), 401

        try:
            expiry = datetime.datetime.fromisoformat(user.otp_expiry or "")
        except ValueError:
            return jsonify({'message': 'OTP expired. Please request a new one.'}), 401

        now = datetime.datetime.now(datetime.timezone.utc)
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=datetime.timezone.utc)
        if now >= expiry:
            user.otp = None
            user.otp_expiry = None
            db.commit()
            return jsonify({'message': 'OTP expired. Please request a new one.'}), 401

        user.otp = None
        user.otp_expiry = None
        db.commit()

        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': now + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm="HS256")

        result = {'token': token, 'role': user.role, 'username': user.name, 'email': user.email}
        return jsonify(result), 200
    finally:
        db.close()


# ─── Blocks ──────────────────────────────────────────────────────────────────
@app.route("/api/blocks", methods=["GET"])
@roles_required("admin")
def get_blocks(cu):
    db = database.SessionLocal()
    blocks = db.query(models.Block).all()
    db.close()
    return jsonify([b.to_dict() for b in blocks])
@app.route("/api/blocks/<string:bid>/houses", methods=["GET"])
@roles_required("admin")
def get_block_houses(cu, bid):
    db = database.SessionLocal()
    houses = db.query(models.House).filter(models.House.block_id == bid).all()
    db.close()
    return jsonify([h.to_dict() for h in houses])

@app.route("/api/houses/<string:hid>", methods=["PUT"])
@roles_required("admin")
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
@roles_required("admin")
def get_staff(cu):
    db = database.SessionLocal()
    q = db.query(models.Staff)
    if request.args.get("category"): q = q.filter(models.Staff.category == request.args.get("category"))
    if request.args.get("date"): q = q.filter(models.Staff.date == request.args.get("date"))
    staff = q.all()
    db.close()
    return jsonify([s.to_dict() for s in staff])

@app.route("/api/staff", methods=["POST"])
@roles_required("admin")
def create_staff(cu):
    db = database.SessionLocal()
    s = models.Staff(**request.json)
    db.add(s); db.commit(); db.refresh(s)
    r = s.to_dict(); db.close()
    return jsonify(r), 201

@app.route("/api/staff/<int:sid>", methods=["PUT"])
@roles_required("admin")
def update_staff(cu, sid):
    db = database.SessionLocal()
    s = db.query(models.Staff).filter(models.Staff.id == sid).first()
    if not s: db.close(); return jsonify({"error": "Not found"}), 404
    for k, v in request.json.items(): setattr(s, k, v)
    db.commit(); db.refresh(s); r = s.to_dict(); db.close()
    return jsonify(r)


# ─── Guest Passes ────────────────────────────────────────────────────────────
@app.route("/api/guests", methods=["GET"])
@roles_required("admin")
def get_guests(cu):
    db = database.SessionLocal()
    g = db.query(models.GuestPass).all()
    db.close()
    return jsonify([x.to_dict() for x in g])

@app.route("/api/guests", methods=["POST"])
@roles_required("admin")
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
    try:
        query = db.query(models.Complaint)
        if cu.role == "resident":
            query = query.filter(models.Complaint.email.ilike(cu.email))
        elif cu.role != "admin":
            return jsonify({"message": "You do not have permission to access complaints."}), 403
        complaints = query.order_by(models.Complaint.created_at.desc()).all()
        return jsonify([complaint.to_dict() for complaint in complaints])
    finally:
        db.close()

@app.route("/api/complaints", methods=["POST"])
@roles_required("resident")
def create_complaint(cu):
    data = request_json_object()
    if data is None:
        return jsonify({"message": "A JSON object is required."}), 400

    apartment_number = data.get("apartment_number") or data.get("unit")
    category = data.get("category")
    description = data.get("complaint_description") or data.get("desc") or ""
    title = data.get("title", "")
    if isinstance(title, str) and title.strip():
        description = f"{title.strip()} - {description}" if description else title.strip()

    if not isinstance(apartment_number, str) or not apartment_number.strip():
        return jsonify({"message": "Apartment number is required."}), 400
    if not isinstance(category, str) or not category.strip():
        return jsonify({"message": "Category is required."}), 400
    if not isinstance(description, str) or not description.strip():
        return jsonify({"message": "Complaint description is required."}), 400
    if len(apartment_number) > 64 or len(category) > 120 or len(description) > 5000:
        return jsonify({"message": "Complaint fields exceed the allowed length."}), 400

    db = database.SessionLocal()
    try:
        complaint = models.Complaint(
            id=f"CP{uuid.uuid4().hex[:12].upper()}",
            name=cu.name,
            email=cu.email,
            apartment_number=apartment_number.strip(),
            category=category.strip(),
            complaint_description=description.strip(),
            status="Pending",
            created_at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        )
        db.add(complaint)
        db.commit()
        db.refresh(complaint)
        result = complaint.to_dict()
    finally:
        db.close()

    try:
        import threading
        threading.Thread(target=send_complaint_email, args=(complaint,), daemon=True).start()
    except Exception as e:
        print(f"Failed to start email thread: {e}")
    return jsonify(result), 201

@app.route("/api/complaints/<string:cid>", methods=["PUT"])
@roles_required("admin")
def update_complaint(cu, cid):
    data = request_json_object()
    if data is None:
        return jsonify({"message": "A JSON object is required."}), 400
    status = data.get("status")
    if not isinstance(status, str) or status not in {"Pending", "In Progress", "Resolved"}:
        return jsonify({"message": "A valid complaint status is required."}), 400

    db = database.SessionLocal()
    try:
        complaint = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
        if complaint is None:
            return jsonify({"error": "Not found"}), 404
        complaint.status = status
        db.commit()
        db.refresh(complaint)
        return jsonify(complaint.to_dict())
    finally:
        db.close()

@app.route("/api/complaints/<string:cid>", methods=["DELETE"])
@roles_required("admin")
def delete_complaint(cu, cid):
    db = database.SessionLocal()
    try:
        complaint = db.query(models.Complaint).filter(models.Complaint.id == cid).first()
        if complaint is None:
            return jsonify({"error": "Not found"}), 404
        db.delete(complaint)
        db.commit()
        return jsonify({"message": "Complaint deleted successfully"})
    finally:
        db.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
