import json
import sqlite3
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

DB_PATH = "tigergram_pro.db"

DOCS_HTML = """<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<title>TigerGram Pro — API Console & ระบบจัดการหลังบ้าน</title>
<style>
  body { font-family: system-ui, -apple-system, sans-serif; background: #fff7ed; color: #1c1917; margin: 0; padding: 24px; }
  .wrap { max-width: 1000px; margin: auto; }
  .header { background: linear-gradient(135deg, #1c1917, #c2410c); color: white; padding: 24px; border-radius: 16px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
  .header h1 { margin: 0 0 6px; font-size: 24px; }
  .badge { display: inline-block; background: #16a34a; color: white; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
  .section-title { font-size: 18px; font-weight: 800; color: #7c2d12; margin: 24px 0 12px; display: flex; align-items: center; justify-content: space-between; }
  .post-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; margin-bottom: 24px; }
  .post-card { background: white; border: 1px solid #fed7aa; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 6px rgba(0,0,0,0.05); display: flex; flex-direction: column; }
  .post-card img { width: 100%; height: 170px; object-fit: cover; background: #ffedd5; }
  .post-body { padding: 14px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; }
  .post-meta { font-size: 12px; color: #78716c; margin-bottom: 6px; }
  .post-cap { font-size: 14px; color: #1c1917; margin-bottom: 12px; line-height: 1.4; }
  .post-form { background: white; border: 2px solid #fdba74; border-radius: 14px; padding: 18px; margin-bottom: 24px; }
  .form-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin-bottom: 10px; }
  input, select { padding: 9px 12px; border: 1px solid #d6d3d1; border-radius: 8px; font-size: 13px; width: 100%; box-sizing: border-box; }
  .card { background: white; border: 1px solid #fed7aa; border-radius: 12px; padding: 12px 16px; margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .method { font-weight: bold; padding: 4px 10px; border-radius: 6px; font-size: 12px; color: white; min-width: 58px; text-align: center; }
  .GET { background: #2563eb; } .POST { background: #16a34a; } .PUT { background: #d97706; } .DELETE { background: #dc2626; }
  .path { font-family: monospace; font-size: 14px; font-weight: bold; color: #1c1917; }
  .desc { color: #57534e; font-size: 13px; flex: 1; }
  button { background: #ea580c; color: white; border: none; padding: 8px 14px; border-radius: 8px; cursor: pointer; font-weight: bold; font-size: 13px; }
  button:hover { background: #c2410c; }
  .btn-del { background: #ef4444; width: 100%; padding: 9px; }
  .btn-del:hover { background: #b91c1c; }
  .btn-post { background: #16a34a; }
  .btn-post:hover { background: #15803d; }
  .btn-refresh { background: #0284c7; }
  pre { background: #1c1917; color: #fb923c; padding: 16px; border-radius: 12px; overflow-x: auto; font-size: 13px; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div>
      <h1>🐅 TigerGram Pro — API Console & ระบบจัดการหลังบ้าน</h1>
      <div>Base URL: <b>http://127.0.0.1:8000</b> &nbsp; <span class="badge">SQLite + Cloudinary (ef9nglvj)</span></div>
    </div>
    <button class="btn-refresh" onclick="loadPosts()">🔄 รีเฟรชข้อมูลทั้งหมด</button>
  </div>

  <div class="section-title"><span>➕ ยิง API สร้างโพสต์ใหม่จากหลังบ้าน (POST /api/feed)</span></div>
  <div class="post-form">
    <div class="form-row">
      <input id="p-user" value="bengal_watcher" placeholder="Username ผู้โพสต์">
      <input id="p-loc" value="เขตรักษาพันธุ์สัตว์ป่าห้วยขาแข้ง" placeholder="สถานที่พบเสือ / อุทยาน">
      <input id="p-tag" value="🐅 เสือโคร่งเบงกอล" placeholder="สายพันธุ์ / หมวดหมู่">
    </div>
    <div class="form-row">
      <input id="p-img" value="https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=900&q=80" placeholder="URL รูปภาพเสือ">
      <input id="p-cap" value="สำรวจร่องรอยและบันทึกภาพเสือโคร่งในผืนป่าอนุรักษ์ 🐅🌿 #TigerGram #SaveTigers" placeholder="แคปชันโพสต์">
    </div>
    <button class="btn-post" onclick="createPostFromAdmin()">🚀 ส่งคำสั่ง POST /api/feed สร้างโพสต์ทันที</button>
  </div>

  <div class="section-title">
    <span>🗂️ จัดการโพสต์เสือทั้งหมดในฐานข้อมูล (เช็ก & ลบโพสต์จากหลังบ้าน)</span>
    <span id="post-count" style="font-size:13px; color:#78716c;"></span>
  </div>
  <div id="posts-container" class="post-grid">กำลังโหลดรายการโพสต์...</div>

  <div class="section-title"><span>🔌 ทดสอบ API Endpoints (เช็กสถานะ / ดึงข้อมูล / ลบข้อมูล)</span></div>
  <div class="card"><span class="method GET">GET</span><span class="path">/</span><span class="desc">เช็กสถานะเซิร์ฟเวอร์และฐานข้อมูล SQLite</span><button onclick="testGet('/')">เช็กสถานะ</button></div>
  <div class="card"><span class="method GET">GET</span><span class="path">/api/users</span><span class="desc">เช็กรายชื่อสมาชิกนักอนุรักษ์เสือทั้งหมด</span><button onclick="testGet('/api/users')">เช็กสมาชิก</button></div>
  <div class="card"><span class="method GET">GET</span><span class="path">/api/feed</span><span class="desc">ดึงรายการโพสต์เสือทั้งหมดในระบบ (JSON)</span><button onclick="testGet('/api/feed')">ดึงโพสต์</button></div>
  <div class="card"><span class="method POST">POST</span><span class="path">/api/feed</span><span class="desc">สร้างโพสต์ใหม่ลงฐานข้อมูล (ใช้ฟอร์มด้านบนได้เลย)</span><button class="btn-post" onclick="createPostFromAdmin()">ยิง POST</button></div>
  <div class="card"><span class="method DELETE">DELETE</span><span class="path">/api/feed/{id}</span><span class="desc">ลบโพสต์ตามหมายเลข ID</span><button style="background:#dc2626" onclick="promptDelete()">ลบด้วย ID</button></div>
  <div class="card"><span class="method GET">GET</span><span class="path">/api/friends</span><span class="desc">เช็กรายชื่อเพื่อนในระบบ</span><button onclick="testGet('/api/friends')">เช็กเพื่อน</button></div>
  <div class="card"><span class="method GET">GET</span><span class="path">/api/chats</span><span class="desc">เช็กประวัติแชท & AI ผู้เชี่ยวชาญเรื่องเสือ</span><button onclick="testGet('/api/chats')">เช็กแชท</button></div>

  <h3>ผลลัพธ์การตอบกลับจาก API (Response JSON):</h3>
  <pre id="out">พร้อมทำงาน กดปุ่มเช็กหรือยิง API ด้านบนได้เลย...</pre>
</div>

<script>
async function loadPosts() {
  const box = document.getElementById('posts-container');
  const res = await fetch('/api/feed');
  const data = await res.json();
  const items = data.items || [];
  document.getElementById('post-count').textContent = 'ทั้งหมด ' + items.length + ' โพสต์';
  if (items.length === 0) {
    box.innerHTML = '<div style="color:#78716c; padding:12px;">ยังไม่มีโพสต์ในฐานข้อมูล</div>';
    return;
  }
  box.innerHTML = items.map(p => `
    <div class="post-card">
      <img src="${p.imageUrl || ''}" onerror="this.style.display='none'">
      <div class="post-body">
        <div>
          <div class="post-meta"><b>ID: #${p.id}</b> • โดย <b>@${p.username}</b> • ❤️ ${p.likeCount || 0}</div>
          <div class="post-cap">${p.caption || '(ไม่มีแคปชัน)'}</div>
        </div>
        <button class="btn-del" onclick="deletePost(${p.id})">🗑️ ลบโพสต์ #${p.id}</button>
      </div>
    </div>
  `).join('');
}

async function createPostFromAdmin() {
  const payload = {
    username: document.getElementById('p-user').value.trim() || 'bengal_watcher',
    locationName: document.getElementById('p-loc').value.trim() || 'ผืนป่าตะวันตก',
    avatarUrl: 'https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=300&q=80',
    imageUrl: document.getElementById('p-img').value.trim(),
    caption: document.getElementById('p-cap').value.trim(),
    speciesTag: document.getElementById('p-tag').value.trim() || '🐅 เสือโคร่ง',
    likeCount: 1,
    isLiked: true,
    createdAt: 'สร้างจาก API Console',
    comments: []
  };
  const res = await fetch('/api/feed', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById('out').textContent = JSON.stringify(data, null, 2);
  loadPosts();
}

async function deletePost(id) {
  if (!confirm('ยืนยันการลบโพสต์หมายเลข #' + id + ' ออกจากฐานข้อมูลถาวร?')) return;
  const res = await fetch('/api/feed/' + id, { method: 'DELETE' });
  const data = await res.json();
  document.getElementById('out').textContent = JSON.stringify(data, null, 2);
  loadPosts();
}

async function promptDelete() {
  const id = prompt('กรอกหมายเลข ID ของโพสต์ที่ต้องการลบ (เช่น 1):');
  if (id) deletePost(id.trim());
}

async function testGet(url) {
  document.getElementById('out').textContent = 'กำลังโหลด ' + url + ' ...';
  const res = await fetch(url);
  const data = await res.json();
  document.getElementById('out').textContent = JSON.stringify(data, null, 2);
}

loadPosts();
</script>
</body>
</html>"""

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS useraccount (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        username TEXT UNIQUE,
        password TEXT,
        display_name TEXT,
        bio TEXT,
        website TEXT,
        avatar_url TEXT,
        tiger_points INTEGER DEFAULT 1500
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS apprecord (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        collection TEXT,
        data_json TEXT
    )""")
    demos = [
        ("tiger@tigergram.com", "bengal_watcher", "password123", "Huai Kha Khaeng Tiger Watch 🐅",
         "บันทึกภาพและติดตามประชากรเสือโคร่งในผืนป่าตะวันตก 🌿📸", "tigergram.wild/huaykhakhaeng",
         "https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=300&q=80", 1500),
        ("siberian@tigergram.com", "amur_snow_tiger", "password123", "Siberian Tiger Archive ❄️🐅",
         "เจาะลึกสายพันธุ์เสือไซบีเรีย เสือโคร่งอินโดจีน และเสือขาวหายาก 🐾", "tigergram.wild/siberian",
         "https://images.unsplash.com/photo-1508817628294-5a453fa0b8fb?w=300&q=80", 1500),
        ("ranger@tigergram.com", "wild_ranger_th", "password123", "ทีมพิทักษ์ป่าและเสือโคร่ง 🌲",
         "ร่วมอนุรักษ์ระบบนิเวศและปกป้องเจ้าป่าแห่งเอเชีย 🐅💚", "tigergram.wild/ranger",
         "https://images.unsplash.com/photo-1549480017-d76466a4b7e8?w=300&q=80", 1500),
    ]
    for d in demos:
        c.execute("INSERT OR IGNORE INTO useraccount (email, username, password, display_name, bio, website, avatar_url, tiger_points) VALUES (?,?,?,?,?,?,?,?)", d)
    conn.commit()
    conn.close()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_OPTIONS(self):
        self._send(200, {})

    def _body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/")
        if path == "/docs":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(DOCS_HTML.encode("utf-8"))
            return
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        if path == "" or path == "/":
            self._send(200, {"status": "TigerGram Pro Backend พร้อมใช้งาน 100%!", "database": DB_PATH, "docs": "http://127.0.0.1:8000/docs"})
        elif path == "/api/users":
            rows = c.execute("SELECT id, email, username, display_name, bio, website, avatar_url, tiger_points FROM useraccount").fetchall()
            items = [{"id": r[0], "email": r[1], "username": r[2], "displayName": r[3], "bio": r[4], "website": r[5], "avatarUrl": r[6], "tigerPoints": r[7]} for r in rows]
            self._send(200, {"items": items})
        elif path.startswith("/api/"):
            col = path.split("/api/")[1]
            rows = c.execute("SELECT id, data_json FROM apprecord WHERE collection=? ORDER BY id DESC", (col,)).fetchall()
            items = []
            for r in rows:
                d = json.loads(r[1])
                d["id"] = r[0]
                items.append(d)
            self._send(200, {"items": items})
        else:
            self._send(404, {"detail": "Not found"})
        conn.close()

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        data = self._body()
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        if path == "/api/auth/register":
            email = data.get("email", "").strip().lower()
            uname = data.get("username", "").strip().lower()
            pw = data.get("password", "")
            dname = data.get("display_name", "").strip() or uname
            if len(pw) < 6:
                conn.close()
                return self._send(400, {"detail": "รหัสผ่านต้องมีอย่างน้อย 6 ตัวอักษร"})
            if c.execute("SELECT 1 FROM useraccount WHERE email=?", (email,)).fetchone():
                conn.close()
                return self._send(400, {"detail": "อีเมลนี้ถูกใช้งานแล้ว"})
            if c.execute("SELECT 1 FROM useraccount WHERE username=?", (uname,)).fetchone():
                conn.close()
                return self._send(400, {"detail": "ชื่อผู้ใช้ (Username) นี้มีคนใช้แล้ว"})
            bio = "คนรักเสือและนักอนุรักษ์สัตว์ป่า 🐅🌿"
            web = "tigergram.wild"
            ava = "https://images.unsplash.com/photo-1561731216-c3a4d99437d5?w=300&q=80"
            c.execute("INSERT INTO useraccount (email, username, password, display_name, bio, website, avatar_url, tiger_points) VALUES (?,?,?,?,?,?,?,1500)",
                      (email, uname, pw, dname, bio, web, ava))
            conn.commit()
            uid = c.lastrowid
            conn.close()
            return self._send(200, {"message": "สมัครสมาชิกสำเร็จ!", "user": {"id": uid, "email": email, "username": uname, "displayName": dname, "bio": bio, "website": web, "avatarUrl": ava, "tigerPoints": 1500}})
        elif path == "/api/auth/login":
            email = data.get("email", "").strip().lower()
            pw = data.get("password", "")
            r = c.execute("SELECT id, email, username, password, display_name, bio, website, avatar_url, tiger_points FROM useraccount WHERE email=?", (email,)).fetchone()
            conn.close()
            if not r or r[3] != pw:
                return self._send(401, {"detail": "อีเมลหรือรหัสผ่านไม่ถูกต้อง"})
            return self._send(200, {"message": "เข้าสู่ระบบสำเร็จ!", "user": {"id": r[0], "email": r[1], "username": r[2], "displayName": r[4], "bio": r[5], "website": r[6], "avatarUrl": r[7], "tigerPoints": r[8]}})
        elif path.startswith("/api/"):
            col = path.split("/api/")[1]
            c.execute("INSERT INTO apprecord (collection, data_json) VALUES (?, ?)", (col, json.dumps(data, ensure_ascii=False)))
            conn.commit()
            data["id"] = c.lastrowid
            conn.close()
            return self._send(200, {"message": "สร้างโพสต์/บันทึกข้อมูลสำเร็จ!", "item": data})
        conn.close()
        self._send(404, {"detail": "Not found"})

    def do_PUT(self):
        path = urlparse(self.path).path.rstrip("/")
        data = self._body()
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        if path.startswith("/api/users/"):
            uid = int(path.split("/api/users/")[1])
            r = c.execute("SELECT display_name, bio, website, avatar_url, tiger_points FROM useraccount WHERE id=?", (uid,)).fetchone()
            if not r:
                conn.close()
                return self._send(404, {"detail": "ไม่พบผู้ใช้งาน"})
            c.execute("UPDATE useraccount SET display_name=?, bio=?, website=?, avatar_url=?, tiger_points=? WHERE id=?",
                      (data.get("displayName", r[0]), data.get("bio", r[1]), data.get("website", r[2]), data.get("avatarUrl", r[3]), data.get("tigerPoints", r[4]), uid))
            conn.commit()
            conn.close()
            return self._send(200, {"message": "อัปเดตโปรไฟล์สำเร็จ!"})
        elif path.startswith("/api/"):
            parts = path.split("/api/")[1].split("/")
            col, rid = parts[0], int(parts[1])
            c.execute("UPDATE apprecord SET data_json=? WHERE id=? AND collection=?", (json.dumps(data, ensure_ascii=False), rid, col))
            conn.commit()
            data["id"] = rid
            conn.close()
            return self._send(200, {"message": "อัปเดตสำเร็จ!", "item": data})
        conn.close()
        self._send(404, {"detail": "Not found"})

    def do_DELETE(self):
        path = urlparse(self.path).path.rstrip("/")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        if path.startswith("/api/"):
            parts = path.split("/api/")[1].split("/")
            if len(parts) == 2 and parts[1].isdigit():
                col, rid = parts[0], int(parts[1])
                c.execute("DELETE FROM apprecord WHERE id=? AND collection=?", (rid, col))
                deleted = c.rowcount
                conn.commit()
                conn.close()
                return self._send(200, {"message": f"ลบข้อมูล ID #{rid} สำเร็จ!" if deleted else f"ไม่พบ ID #{rid}", "deleted": deleted})
        conn.close()
        self._send(404, {"detail": "Not found"})

if __name__ == "__main__":
    init_db()
    print("Application startup complete. Server running on http://127.0.0.1:8000")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
