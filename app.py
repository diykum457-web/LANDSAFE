import os,sqlite3
from functools import wraps
from flask import Flask,render_template,request,jsonify,redirect,url_for,session
from werkzeug.security import generate_password_hash,check_password_hash
BASE=os.path.dirname(os.path.abspath(__file__)); DB=os.environ.get("DATABASE_PATH",os.path.join(BASE,"landsafe.db"))
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY","change-this-before-deploy")
V=[{"id":"irshalwadi","name":"Irshalwadi","lat":18.93287,"lng":73.23446},{"id":"manivali","name":"Manivali (Chowk Manivali)","lat":18.9156,"lng":73.2392},{"id":"nanivali","name":"Nanivali","lat":18.9231,"lng":73.2445},{"id":"nadhal","name":"Nadhal","lat":18.9165,"lng":73.2264},{"id":"chowk","name":"Chowk","lat":18.9088,"lng":73.2340},{"id":"morbe","name":"Morbe","lat":18.9143,"lng":73.2616}]
L=[("irshalwadi","manivali"),("irshalwadi","nanivali"),("irshalwadi","nadhal"),("manivali","nanivali"),("manivali","chowk"),("manivali","morbe"),("nadhal","chowk"),("nanivali","morbe"),("chowk","morbe")]
def con():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 os.makedirs(os.path.dirname(DB) or ".",exist_ok=True)
 with con() as c:
  c.execute("CREATE TABLE IF NOT EXISTS roads(id INTEGER PRIMARY KEY,source TEXT,destination TEXT,status TEXT DEFAULT 'unknown',reason TEXT DEFAULT '',message TEXT DEFAULT '',updated_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  c.execute("CREATE TABLE IF NOT EXISTS announcements(id INTEGER PRIMARY KEY,title TEXT,message TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  c.execute("CREATE TABLE IF NOT EXISTS admins(username TEXT PRIMARY KEY,pwh TEXT)")
  if not c.execute("SELECT count(*) FROM roads").fetchone()[0]:
   for a,b in L:c.execute("INSERT INTO roads(source,destination) VALUES(?,?)",(a,b))
  if not c.execute("SELECT count(*) FROM admins").fetchone()[0]:
   c.execute("INSERT INTO admins VALUES(?,?)",(os.getenv("ADMIN_USER","controller"),generate_password_hash(os.getenv("ADMIN_PASSWORD","ChangeThisPassword123!"))))
init()
def auth(f):
 @wraps(f)
 def w(*a,**k):
  if not session.get("admin"):return redirect("/login")
  return f(*a,**k)
 return w
@app.after_request
def headers(r):r.headers["Cache-Control"]="no-store, no-cache, must-revalidate, max-age=0";return r
@app.get("/")
def home():return render_template("index.html")
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="POST":
  with con() as c:u=c.execute("SELECT * FROM admins WHERE username=?",(request.form.get("username",""),)).fetchone()
  if u and check_password_hash(u["pwh"],request.form.get("password","")):session.clear();session["admin"]=u["username"];return redirect("/admin")
  return render_template("login.html",error="Incorrect username or password."),401
 return render_template("login.html")
@app.get("/logout")
def logout():session.clear();return redirect("/")
@app.get("/admin")
@auth
def admin():return render_template("admin.html")
@app.get("/api/data")
def data():
 with con() as c:r=[dict(x) for x in c.execute("SELECT * FROM roads ORDER BY id")];n=[dict(x) for x in c.execute("SELECT * FROM announcements ORDER BY id DESC LIMIT 30")]
 return jsonify(villages=V,roads=r,announcements=n)
@app.post("/api/roads/<int:i>")
@auth
def update(i):
 d=request.get_json(force=True)
 if d.get("status") not in ["safe","caution","blocked","unknown"]:return jsonify(error="Invalid status"),400
 with con() as c:q=c.execute("UPDATE roads SET status=?,reason=?,message=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",(d["status"],d.get("reason","")[:120],d.get("message","")[:500],i))
 return (jsonify(ok=True) if q.rowcount else (jsonify(error="Not found"),404))
@app.post("/api/announcements")
@auth
def announce():
 d=request.get_json(force=True);t=d.get("title","").strip();m=d.get("message","").strip()
 if not t or not m:return jsonify(error="Title and message required"),400
 with con() as c:c.execute("INSERT INTO announcements(title,message) VALUES(?,?)",(t[:100],m[:500]))
 return jsonify(ok=True)
@app.delete("/api/announcements/<int:i>")
@auth
def delete(i):
 with con() as c:c.execute("DELETE FROM announcements WHERE id=?",(i,))
 return jsonify(ok=True)
if __name__=="__main__":app.run(host="0.0.0.0",port=int(os.getenv("PORT",5000)))
