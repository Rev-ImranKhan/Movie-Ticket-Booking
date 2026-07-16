from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime, date, timedelta
import sqlite3, hashlib

app = Flask(__name__)
app.secret_key = "movie_secret_2026"
DB = "movie.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def hp(p): return hashlib.md5(p.encode()).hexdigest()
def now(): return datetime.now().strftime("%d/%m/%Y %H:%M")
def today(): return date.today().strftime("%d/%m/%Y")

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY, name TEXT, email TEXT UNIQUE,
        password TEXT, role TEXT DEFAULT 'user', phone TEXT, joined TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS movies (
        id TEXT PRIMARY KEY, title TEXT, genre TEXT,
        language TEXT, duration INTEGER, rating TEXT,
        description TEXT, cast TEXT, image_emoji TEXT,
        imdb REAL, status TEXT DEFAULT 'Now Showing')''')

    c.execute('''CREATE TABLE IF NOT EXISTS shows (
        id TEXT PRIMARY KEY, movie_id TEXT, movie_title TEXT,
        show_date TEXT, show_time TEXT, screen TEXT,
        total_seats INTEGER, booked_seats TEXT DEFAULT "",
        price_normal REAL, price_premium REAL, status TEXT DEFAULT 'Active')''')

    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
        id TEXT PRIMARY KEY, user_id TEXT, user_name TEXT,
        show_id TEXT, movie_title TEXT, show_date TEXT,
        show_time TEXT, screen TEXT, seats TEXT,
        seat_type TEXT, total REAL, status TEXT DEFAULT 'Confirmed',
        booked_on TEXT)''')

    # Users
    if not c.execute("SELECT * FROM users WHERE email='admin@cineplex.com'").fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?)",
            ("U001","Admin","admin@cineplex.com",hp("admin123"),"admin","9999999999",today()))
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?)",
            ("U002","Rony","rony@email.com",hp("user123"),"user","9876543210",today()))
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?)",
            ("U003","Alina","alina@email.com",hp("user123"),"user","9812345678",today()))

    # Movies
    if not c.execute("SELECT * FROM movies").fetchone():
        movies = [
            ("M001","Pushpa 3: The Rule","Action/Drama","Hindi/Telugu",175,"U/A","The saga continues as Pushpa Raj faces his biggest challenge yet. Allu Arjun delivers a powerhouse performance in this blockbuster sequel.","Allu Arjun, Rashmika Mandanna, Fahadh Faasil","🔥",9.1,"Now Showing"),
            ("M002","Kalki 2898 AD - Part 2","Sci-Fi/Action","Hindi/Telugu",180,"U/A","The epic continuation of the Kalki universe. Prabhas returns in this mega-budget dystopian spectacle.","Prabhas, Deepika Padukone, Amitabh Bachchan","🤖",8.8,"Now Showing"),
            ("M003","Dunki 2","Drama/Comedy","Hindi",155,"U","Shah Rukh Khan returns in this heartwarming sequel about dreams, friendship and belonging.","Shah Rukh Khan, Taapsee Pannu, Vicky Kaushal","🌍",8.5,"Now Showing"),
            ("M004","War 2","Action/Thriller","Hindi",160,"U/A","The ultimate spy showdown. Hrithik Roshan vs Jr NTR in a breathtaking action thriller.","Hrithik Roshan, Jr NTR, Kiara Advani","💥",8.9,"Now Showing"),
            ("M005","Stree 3","Horror/Comedy","Hindi",140,"U/A","The gang is back! More laughs, more scares and a brand new supernatural mystery.","Rajkummar Rao, Shraddha Kapoor, Aparshakti Khurana","👻",9.0,"Now Showing"),
            ("M006","Avengers: Doomsday","Action/Sci-Fi","English",190,"U/A","The Marvel universe reassembles for the most epic showdown in cinematic history.","Robert Downey Jr, Chris Evans, Scarlett Johansson","⚡",9.3,"Now Showing"),
            ("M007","KGF Chapter 3","Action","Kannada/Hindi",185,"A","Rocky returns from the dead in this explosive third chapter of the KGF saga.","Yash, Sanjay Dutt, Raveena Tandon","💎",8.7,"Coming Soon"),
            ("M008","Animal Park","Action/Drama","Hindi",170,"A","The sequel to the blockbuster Animal. Ranbir Kapoor goes even darker in this intense drama.","Ranbir Kapoor, Rashmika Mandanna, Bobby Deol","🐯",8.4,"Coming Soon"),
        ]
        c.executemany("INSERT INTO movies VALUES (?,?,?,?,?,?,?,?,?,?,?)", movies)

    # Shows
    if not c.execute("SELECT * FROM shows").fetchone():
        d0 = date.today()
        shows = []
        sid = 1
        for day_offset in range(5):
            show_date = (d0 + timedelta(days=day_offset)).strftime("%d/%m/%Y")
            for movie_id, movie_title, times in [
                ("M001","Pushpa 3: The Rule",["10:00 AM","01:30 PM","05:00 PM","09:00 PM"]),
                ("M002","Kalki 2898 AD - Part 2",["11:00 AM","03:00 PM","07:00 PM"]),
                ("M003","Dunki 2",["10:30 AM","02:00 PM","06:30 PM"]),
                ("M004","War 2",["12:00 PM","04:00 PM","08:30 PM"]),
                ("M005","Stree 3",["11:30 AM","03:30 PM","07:30 PM"]),
                ("M006","Avengers: Doomsday",["09:30 AM","01:00 PM","05:30 PM","10:00 PM"]),
            ]:
                for i, time in enumerate(times):
                    screen = f"Screen {(sid%4)+1}"
                    shows.append((
                        f"S{sid:03d}", movie_id, movie_title,
                        show_date, time, screen,
                        60, "", 200, 350, "Active"
                    ))
                    sid += 1
        c.executemany("INSERT INTO shows VALUES (?,?,?,?,?,?,?,?,?,?,?)", shows)

        # Sample bookings
        bookings = [
            ("B001","U002","Rony","S001","Pushpa 3: The Rule",d0.strftime("%d/%m/%Y"),"10:00 AM","Screen 2","A1,A2","Normal",400,"Confirmed",now()),
            ("B002","U003","Alina","S002","Pushpa 3: The Rule",d0.strftime("%d/%m/%Y"),"01:30 PM","Screen 3","B3,B4,B5","Premium",1050,"Confirmed",now()),
            ("B003","U002","Rony","S010","Avengers: Doomsday",d0.strftime("%d/%m/%Y"),"09:30 AM","Screen 1","C1,C2","Normal",400,"Cancelled",now()),
        ]
        c.executemany("INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", bookings)

    conn.commit()
    conn.close()

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error":"Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated

@app.route("/")
def index(): return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        d = request.get_json()
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?",
            (d["email"], hp(d["password"]))).fetchone()
        conn.close()
        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]
            return jsonify({"ok":True})
        return jsonify({"ok":False,"msg":"Invalid credentials!"})
    return render_template("index.html")

@app.route("/signup", methods=["POST"])
def signup():
    d = request.get_json()
    if not d.get("name") or not d.get("email") or not d.get("password"):
        return jsonify({"ok":False,"msg":"Fill all fields!"})
    conn = get_db()
    if conn.execute("SELECT * FROM users WHERE email=?", (d["email"],)).fetchone():
        conn.close()
        return jsonify({"ok":False,"msg":"Email already registered!"})
    uid = "U"+str(int(datetime.now().timestamp()))
    conn.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?)",
        (uid,d["name"],d["email"],hp(d["password"]),"user",d.get("phone",""),today()))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/api/session")
def get_session():
    if "user_id" in session:
        return jsonify({"logged_in":True,"name":session["user_name"],"role":session["user_role"],"id":session["user_id"]})
    return jsonify({"logged_in":False})

@app.route("/api/dashboard")
@login_required
def dashboard():
    conn = get_db()
    total_movies   = conn.execute("SELECT COUNT(*) FROM movies WHERE status='Now Showing'").fetchone()[0]
    total_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'").fetchone()[0]
    total_revenue  = conn.execute("SELECT COALESCE(SUM(total),0) FROM bookings WHERE status='Confirmed'").fetchone()[0]
    my_bookings    = conn.execute("SELECT COUNT(*) FROM bookings WHERE user_id=? AND status='Confirmed'",(session["user_id"],)).fetchone()[0]
    now_showing    = [dict(r) for r in conn.execute("SELECT * FROM movies WHERE status='Now Showing'").fetchall()]
    coming_soon    = [dict(r) for r in conn.execute("SELECT * FROM movies WHERE status='Coming Soon'").fetchall()]
    my_recent      = [dict(r) for r in conn.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY rowid DESC LIMIT 3",(session["user_id"],)).fetchall()]
    conn.close()
    return jsonify({"total_movies":total_movies,"total_bookings":total_bookings,
        "total_revenue":total_revenue,"my_bookings":my_bookings,
        "now_showing":now_showing,"coming_soon":coming_soon,"my_recent":my_recent})

@app.route("/api/movies")
@login_required
def get_movies():
    conn = get_db()
    movies = [dict(r) for r in conn.execute("SELECT * FROM movies ORDER BY status,imdb DESC").fetchall()]
    conn.close()
    return jsonify(movies)

@app.route("/api/movies", methods=["POST"])
@login_required
def add_movie():
    if session["user_role"] != "admin": return jsonify({"error":"Forbidden"}),403
    d = request.get_json()
    mid = "M"+str(int(datetime.now().timestamp()))
    conn = get_db()
    conn.execute("INSERT INTO movies VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (mid,d["title"],d.get("genre",""),d.get("language","Hindi"),
         int(d.get("duration",120)),d.get("rating","U/A"),
         d.get("description",""),d.get("cast",""),
         d.get("image_emoji","🎬"),float(d.get("imdb",7.0)),d.get("status","Now Showing")))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/movies/<mid>", methods=["PUT"])
@login_required
def update_movie(mid):
    if session["user_role"] != "admin": return jsonify({"error":"Forbidden"}),403
    d = request.get_json()
    conn = get_db()
    conn.execute("UPDATE movies SET title=?,genre=?,language=?,duration=?,rating=?,description=?,cast=?,image_emoji=?,imdb=?,status=? WHERE id=?",
        (d["title"],d["genre"],d["language"],int(d["duration"]),d["rating"],
         d["description"],d["cast"],d.get("image_emoji","🎬"),float(d["imdb"]),d["status"],mid))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/movies/<mid>", methods=["DELETE"])
@login_required
def delete_movie(mid):
    if session["user_role"] != "admin": return jsonify({"error":"Forbidden"}),403
    conn = get_db()
    conn.execute("DELETE FROM movies WHERE id=?", (mid,))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/shows/<movie_id>")
@login_required
def get_shows(movie_id):
    conn = get_db()
    shows = [dict(r) for r in conn.execute(
        "SELECT * FROM shows WHERE movie_id=? AND status='Active' ORDER BY show_date,show_time",(movie_id,)).fetchall()]
    conn.close()
    return jsonify(shows)

@app.route("/api/shows", methods=["POST"])
@login_required
def add_show():
    if session["user_role"] != "admin": return jsonify({"error":"Forbidden"}),403
    d = request.get_json()
    conn = get_db()
    movie = conn.execute("SELECT * FROM movies WHERE id=?", (d["movie_id"],)).fetchone()
    if not movie: conn.close(); return jsonify({"ok":False,"msg":"Movie not found!"})
    sid = "S"+str(int(datetime.now().timestamp()))
    conn.execute("INSERT INTO shows VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (sid,d["movie_id"],movie["title"],d["show_date"],d["show_time"],
         d.get("screen","Screen 1"),int(d.get("total_seats",60)),"",
         float(d.get("price_normal",200)),float(d.get("price_premium",350)),"Active"))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/shows/<sid>/seats")
@login_required
def get_seats(sid):
    conn = get_db()
    show = conn.execute("SELECT * FROM shows WHERE id=?", (sid,)).fetchone()
    conn.close()
    if not show: return jsonify({"error":"Not found"}),404
    booked = show["booked_seats"].split(",") if show["booked_seats"] else []
    seats = []
    rows = ["A","B","C","D","E","F"]
    for row in rows:
        for num in range(1,11):
            seat_id = f"{row}{num}"
            seat_type = "Premium" if row in ["A","B"] else "Normal"
            price = show["price_premium"] if seat_type=="Premium" else show["price_normal"]
            seats.append({"id":seat_id,"type":seat_type,"price":price,
                         "booked": seat_id in booked})
    return jsonify({"seats":seats,"show":dict(show),"booked":booked})

@app.route("/api/bookings", methods=["POST"])
@login_required
def book_tickets():
    d = request.get_json()
    if not d.get("seats"): return jsonify({"ok":False,"msg":"No seats selected!"})
    conn = get_db()
    show = conn.execute("SELECT * FROM shows WHERE id=?", (d["show_id"],)).fetchone()
    if not show: conn.close(); return jsonify({"ok":False,"msg":"Show not found!"})
    booked = show["booked_seats"].split(",") if show["booked_seats"] else []
    seats = d["seats"]
    for s in seats:
        if s in booked:
            conn.close()
            return jsonify({"ok":False,"msg":f"Seat {s} already booked!"})
    new_booked = booked + seats
    conn.execute("UPDATE shows SET booked_seats=? WHERE id=?",(",".join(new_booked),d["show_id"]))
    bid = "B"+str(int(datetime.now().timestamp()))
    seat_type = d.get("seat_type","Normal")
    price = show["price_premium"] if seat_type=="Premium" else show["price_normal"]
    total = price * len(seats)
    conn.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (bid,session["user_id"],session["user_name"],d["show_id"],
         show["movie_title"],show["show_date"],show["show_time"],
         show["screen"],",".join(seats),seat_type,total,"Confirmed",now()))
    conn.commit(); conn.close()
    return jsonify({"ok":True,"booking_id":bid,"total":total,"seats":seats})

@app.route("/api/bookings")
@login_required
def get_bookings():
    conn = get_db()
    if session["user_role"]=="admin":
        bookings = [dict(r) for r in conn.execute("SELECT * FROM bookings ORDER BY rowid DESC").fetchall()]
    else:
        bookings = [dict(r) for r in conn.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY rowid DESC",(session["user_id"],)).fetchall()]
    conn.close()
    return jsonify(bookings)

@app.route("/api/bookings/<bid>/cancel", methods=["PUT"])
@login_required
def cancel_booking(bid):
    conn = get_db()
    booking = conn.execute("SELECT * FROM bookings WHERE id=?", (bid,)).fetchone()
    if not booking: conn.close(); return jsonify({"ok":False})
    if booking["user_id"]!=session["user_id"] and session["user_role"]!="admin":
        conn.close(); return jsonify({"error":"Forbidden"}),403
    seats = booking["seats"].split(",") if booking["seats"] else []
    show = conn.execute("SELECT * FROM shows WHERE id=?", (booking["show_id"],)).fetchone()
    if show:
        booked = show["booked_seats"].split(",") if show["booked_seats"] else []
        updated = [s for s in booked if s not in seats]
        conn.execute("UPDATE shows SET booked_seats=? WHERE id=?",(",".join(updated),booking["show_id"]))
    conn.execute("UPDATE bookings SET status='Cancelled' WHERE id=?", (bid,))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/admin/stats")
@login_required
def admin_stats():
    if session["user_role"]!="admin": return jsonify({"error":"Forbidden"}),403
    conn = get_db()
    stats = {
        "total_movies": conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0],
        "total_shows":  conn.execute("SELECT COUNT(*) FROM shows").fetchone()[0],
        "total_bookings":conn.execute("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'").fetchone()[0],
        "total_revenue": conn.execute("SELECT COALESCE(SUM(total),0) FROM bookings WHERE status='Confirmed'").fetchone()[0],
        "all_bookings":  [dict(r) for r in conn.execute("SELECT * FROM bookings ORDER BY rowid DESC").fetchall()],
        "all_shows":     [dict(r) for r in conn.execute("SELECT s.*,m.image_emoji FROM shows s JOIN movies m ON s.movie_id=m.id ORDER BY show_date,show_time").fetchall()],
    }
    conn.close()
    return jsonify(stats)

@app.route("/api/users")
@login_required
def get_users():
    if session["user_role"]!="admin": return jsonify({"error":"Forbidden"}),403
    conn = get_db()
    users = [dict(r) for r in conn.execute("SELECT id,name,email,role,phone,joined FROM users").fetchall()]
    conn.close()
    return jsonify(users)

if __name__ == "__main__":
    init_db()
    print("="*45)
    print("   CINEPLEX - Movie Ticket Booking")
    print("="*45)
    print("   Open: http://localhost:5000")
    print("   Admin: admin@cineplex.com / admin123")
    print("   User:  rony@email.com     / user123")
    print("="*45)
    app.run(debug=True)
