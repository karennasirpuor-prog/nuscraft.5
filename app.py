import os, sqlite3, hashlib, secrets, time, json, mimetypes
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, UploadFile, File, Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import jwt

BASE = Path(__file__).parent
DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
UPLOAD_DIR = DATA_DIR / "uploads"
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DB = DATA_DIR / "nuschat.sqlite3"
SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    SECRET = secrets.token_urlsafe(48)
    print("WARNING: SECRET_KEY is temporary. Set a stable secret in production.")
ALGORITHM = "HS256"
TOKEN_TTL = 60 * 60 * 24 * 7
MAX_UPLOAD = 15 * 1024 * 1024

app = FastAPI(title="NUS Chat API", version="0.1.0")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")

def db():
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
          display_name TEXT NOT NULL, password_hash TEXT NOT NULL,
          bio TEXT NOT NULL DEFAULT '', avatar TEXT NOT NULL DEFAULT '',
          created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS rooms(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          kind TEXT NOT NULL CHECK(kind IN ('direct','group')),
          created_by INTEGER NOT NULL REFERENCES users(id), created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS room_members(
          room_id INTEGER NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          PRIMARY KEY(room_id,user_id)
        );
        CREATE TABLE IF NOT EXISTS messages(
          id INTEGER PRIMARY KEY AUTOINCREMENT, room_id INTEGER NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
          sender_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL DEFAULT '',
          attachment TEXT NOT NULL DEFAULT '', created_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_messages_room ON messages(room_id,id);
        """)
init_db()

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        return secrets.compare_digest(actual.hex(), digest_hex)
    except Exception:
        return False

def make_token(user_id: int) -> str:
    return jwt.encode({"sub": str(user_id), "exp": int(time.time()) + TOKEN_TTL}, SECRET, algorithm=ALGORITHM)

def get_user_id(authorization: Optional[str] = Header(default=None)) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "ابتدا وارد حساب شوید")
    try:
        payload = jwt.decode(authorization[7:], SECRET, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except Exception:
        raise HTTPException(401, "نشست نامعتبر یا منقضی شده است")

def public_user(row):
    return {"id": row["id"], "username": row["username"], "display_name": row["display_name"],
            "bio": row["bio"], "avatar": row["avatar"]}

class Register(BaseModel):
    username: str = Field(min_length=3, max_length=24, pattern=r"^[a-zA-Z0-9_]+$")
    display_name: str = Field(min_length=1, max_length=48)
    password: str = Field(min_length=8, max_length=128)

class Login(BaseModel):
    username: str
    password: str

class Profile(BaseModel):
    display_name: str = Field(min_length=1, max_length=48)
    bio: str = Field(default="", max_length=240)

class MessageIn(BaseModel):
    body: str = Field(default="", max_length=5000)

class GroupIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    member_ids: list[int] = Field(default_factory=list, max_length=100)

@app.get("/api/health")
def health():
    return {"ok": True, "service": "nus-chat"}

@app.post("/api/register")
def register(data: Register):
    with db() as c:
        try:
            cur = c.execute("INSERT INTO users(username,display_name,password_hash,created_at) VALUES(?,?,?,?)",
                (data.username.lower(), data.display_name.strip(), hash_password(data.password), int(time.time())))
            uid = cur.lastrowid
        except sqlite3.IntegrityError:
            raise HTTPException(409, "این نام کاربری قبلاً ثبت شده است")
    return {"token": make_token(uid), "user": {"id": uid, "username": data.username.lower(), "display_name": data.display_name, "bio": "", "avatar": ""}}

@app.post("/api/login")
def login(data: Login):
    with db() as c:
        row = c.execute("SELECT * FROM users WHERE username=?", (data.username.lower(),)).fetchone()
    if not row or not verify_password(data.password, row["password_hash"]):
        raise HTTPException(401, "نام کاربری یا رمز عبور اشتباه است")
    return {"token": make_token(row["id"]), "user": public_user(row)}

@app.get("/api/me")
def me(uid: int = Depends(get_user_id)):
    with db() as c:
        row = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not row: raise HTTPException(404, "کاربر پیدا نشد")
    return public_user(row)

@app.put("/api/me")
def update_me(data: Profile, uid: int = Depends(get_user_id)):
    with db() as c:
        c.execute("UPDATE users SET display_name=?,bio=? WHERE id=?", (data.display_name.strip(), data.bio, uid))
        row = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    return public_user(row)

@app.get("/api/users")
def users(q: str = "", uid: int = Depends(get_user_id)):
    q = q.strip().lower()[:40]
    with db() as c:
        rows = c.execute("SELECT * FROM users WHERE id<>? AND (username LIKE ? OR display_name LIKE ?) ORDER BY username LIMIT 50",
                         (uid, f"%{q}%", f"%{q}%")).fetchall()
    return [public_user(r) for r in rows]

def room_access(c, room_id, uid):
    return c.execute("SELECT 1 FROM room_members WHERE room_id=? AND user_id=?", (room_id, uid)).fetchone() is not None

@app.get("/api/rooms")
def rooms(uid: int = Depends(get_user_id)):
    with db() as c:
        rows = c.execute("""
          SELECT r.id,r.name,r.kind,r.created_at,
          (SELECT body FROM messages WHERE room_id=r.id ORDER BY id DESC LIMIT 1) last_message
          FROM rooms r JOIN room_members m ON m.room_id=r.id
          WHERE m.user_id=? ORDER BY r.id DESC
        """, (uid,)).fetchall()
    return [dict(r) for r in rows]

@app.post("/api/direct/{other_id}")
def direct(other_id: int, uid: int = Depends(get_user_id)):
    if other_id == uid: raise HTTPException(400, "نمی‌توانید با خودتان گفتگو بسازید")
    with db() as c:
        if not c.execute("SELECT 1 FROM users WHERE id=?", (other_id,)).fetchone(): raise HTTPException(404, "کاربر پیدا نشد")
        found = c.execute("""
          SELECT r.id FROM rooms r
          JOIN room_members a ON a.room_id=r.id AND a.user_id=?
          JOIN room_members b ON b.room_id=r.id AND b.user_id=?
          WHERE r.kind='direct' LIMIT 1
        """, (uid, other_id)).fetchone()
        if found: return {"room_id": found["id"]}
        cur = c.execute("INSERT INTO rooms(name,kind,created_by,created_at) VALUES(?,?,?,?)",
                        ("گفتگوی خصوصی", "direct", uid, int(time.time())))
        rid = cur.lastrowid
        c.executemany("INSERT INTO room_members(room_id,user_id) VALUES(?,?)", [(rid,uid),(rid,other_id)])
    return {"room_id": rid}

@app.post("/api/groups")
def create_group(data: GroupIn, uid: int = Depends(get_user_id)):
    ids = list(set([uid] + data.member_ids))
    with db() as c:
        existing = c.execute(f"SELECT id FROM users WHERE id IN ({','.join('?'*len(ids))})", ids).fetchall()
        if len(existing) != len(ids): raise HTTPException(400, "یکی از اعضا پیدا نشد")
        cur = c.execute("INSERT INTO rooms(name,kind,created_by,created_at) VALUES(?,?,?,?)",
                        (data.name.strip(), "group", uid, int(time.time())))
        rid = cur.lastrowid
        c.executemany("INSERT INTO room_members(room_id,user_id) VALUES(?,?)", [(rid,x) for x in ids])
    return {"room_id": rid}

@app.get("/api/rooms/{room_id}/messages")
def history(room_id: int, before: int = 0, uid: int = Depends(get_user_id)):
    with db() as c:
        if not room_access(c, room_id, uid): raise HTTPException(403, "دسترسی ندارید")
        rows = c.execute("""
          SELECT m.*,u.username,u.display_name,u.avatar FROM messages m JOIN users u ON u.id=m.sender_id
          WHERE m.room_id=? AND (?=0 OR m.id<?) ORDER BY m.id DESC LIMIT 100
        """, (room_id,before,before)).fetchall()
    return [dict(r) for r in reversed(rows)]

class Hub:
    def __init__(self): self.connections: dict[int,set[WebSocket]] = {}
    async def connect(self, room_id, ws):
        await ws.accept()
        self.connections.setdefault(room_id,set()).add(ws)
    def disconnect(self, room_id, ws):
        self.connections.get(room_id,set()).discard(ws)
    async def broadcast(self, room_id, payload):
        dead=[]
        for ws in list(self.connections.get(room_id,set())):
            try: await ws.send_json(payload)
            except Exception: dead.append(ws)
        for ws in dead: self.disconnect(room_id,ws)
hub = Hub()

@app.websocket("/ws/{room_id}")
async def websocket_chat(ws: WebSocket, room_id: int, token: str):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        uid = int(payload["sub"])
    except Exception:
        await ws.close(code=1008); return
    with db() as c:
        if not room_access(c, room_id, uid):
            await ws.close(code=1008); return
    await hub.connect(room_id, ws)
    try:
        while True:
            raw = await ws.receive_text()
            try: data = json.loads(raw)
            except json.JSONDecodeError: continue
            body = str(data.get("body","")).strip()[:5000]
            if not body: continue
            with db() as c:
                cur = c.execute("INSERT INTO messages(room_id,sender_id,body,created_at) VALUES(?,?,?,?)",
                                (room_id,uid,body,int(time.time())))
                msg = c.execute("""SELECT m.*,u.username,u.display_name,u.avatar FROM messages m
                                   JOIN users u ON u.id=m.sender_id WHERE m.id=?""",(cur.lastrowid,)).fetchone()
            await hub.broadcast(room_id, {"type":"message","message":dict(msg)})
    except WebSocketDisconnect:
        hub.disconnect(room_id,ws)
    except Exception:
        hub.disconnect(room_id,ws)
        await ws.close()

@app.post("/api/rooms/{room_id}/upload")
async def upload(room_id: int, file: UploadFile = File(...), uid: int = Depends(get_user_id)):
    with db() as c:
        if not room_access(c, room_id, uid): raise HTTPException(403, "دسترسی ندارید")
    allowed = {"image/png","image/jpeg","image/gif","image/webp","audio/mpeg","audio/ogg","audio/webm","application/pdf"}
    if file.content_type not in allowed: raise HTTPException(415, "این نوع فایل پشتیبانی نمی‌شود")
    content = await file.read(MAX_UPLOAD + 1)
    if len(content) > MAX_UPLOAD: raise HTTPException(413, "حداکثر حجم فایل ۱۵ مگابایت است")
    suffix = Path(file.filename or "").suffix[:10]
    name = secrets.token_hex(16) + suffix
    (UPLOAD_DIR / name).write_bytes(content)
    url = f"/uploads/{name}"
    with db() as c:
        cur = c.execute("INSERT INTO messages(room_id,sender_id,body,attachment,created_at) VALUES(?,?,?,?,?)",
                        (room_id,uid,file.filename or "فایل",url,int(time.time())))
        msg = c.execute("""SELECT m.*,u.username,u.display_name,u.avatar FROM messages m
                           JOIN users u ON u.id=m.sender_id WHERE m.id=?""",(cur.lastrowid,)).fetchone()
    await hub.broadcast(room_id, {"type":"message","message":dict(msg)})
    return {"url": url}

@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")
