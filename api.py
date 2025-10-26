from flask import Flask, request, g, make_response

app = Flask(__name__)

import hashlib

auth_hash = hashlib.sha256(b"Dirty Hill API Test").hexdigest()
print(auth_hash)

import sqlite3

DATABASE = 'dirtyhill.sqlite'

con = sqlite3.connect(DATABASE)
cur = con.cursor()

cur.execute('''
    CREATE TABLE IF NOT EXISTS times (
        id INTEGER,
        time INTEGER
    )
''')

cur.execute('''
    CREATE TABLE IF NOT EXISTS people (
        id INTEGER,
        name TEXT
    )
''')

con.commit()

def cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

def check_auth(r):
    auth = r.headers.get("Authorization")
    if auth is None:
        return "Provide Authorization", 401
    elif auth == auth_hash:
        return "Success", 200
    else:
        return "Invalid Authorization", 401

@app.route("/api/time/add", methods=['POST'])
def add_time():
    a_msg,a_status = check_auth(request)
    if a_status != 200:
        return a_msg, a_status

    db = get_db()
    cur = db.cursor()
    r_json = request.json
    time_id = r_json['id']
    time_ms = r_json['time']
    cur.execute('INSERT INTO times (id, time) VALUES (?, ?)', (time_id, time_ms))
    db.commit()
    return "Done"


@app.route("/api/time/", methods=['GET'])
def get_time():
    a_msg,a_status = check_auth(request)
    if a_status != 200:
        return a_msg, a_status
    db = get_db()
    cur = db.cursor()
    time_id = request.args.get('id', type=int)
    sort_order = request.args.get('sort', default=None, type=str)

    if sort_order is None:
        sort = ""
    elif sort_order not in ['asc', 'desc']:
        return "Invalid sort order.", 400
    else:
        sort = f" ORDER BY time {sort_order.upper()}"

    if time_id is not None:
        cur.execute("SELECT * FROM times WHERE id = ?" + sort, (time_id,))
    else:
        cur.execute("SELECT * FROM times" + sort)

    rows = cur.fetchall()
    return [dict(row) for row in rows]

@app.route("/api/leaderboard", methods=['GET', 'OPTIONS'])
def get_leaderboard():
    if request.method == "OPTIONS":
        response = make_response("", 204)
        return cors_headers(response)

    a_msg,a_status = check_auth(request)
    if a_status != 200:
        return a_msg, a_status
    db = get_db()
    cur = db.cursor()
    cur.execute("""SELECT id, MIN(time) AS time
        FROM times
        GROUP BY id
        ORDER BY time ASC;
    """)
    rows = cur.fetchall()

    response = make_response([dict(row) for row in rows], 200)
    return cors_headers(response)

@app.route("/api/people/", methods=['GET', 'OPTIONS'])
def get_people():
    if request.method == "OPTIONS":
        response = make_response("", 204)
        return cors_headers(response)

    a_msg,a_status = check_auth(request)
    if a_status != 200:
        return a_msg, a_status
    db = get_db()
    cur = db.cursor()

    person_id = request.args.get('id', type=int)

    if person_id is not None:
        cur.execute("SELECT * FROM people WHERE id = ?", (person_id,))
    else:
        cur.execute("SELECT * FROM people ORDER BY id")

    rows = cur.fetchall()

    response = make_response([dict(row) for row in rows], 200)
    return cors_headers(response)
    

@app.route("/api/people/add", methods=['POST'])
def add_people():
    a_msg,a_status = check_auth(request)
    if a_status != 200:
        return a_msg, a_status
    db = get_db()
    cur = db.cursor()
    r_json = request.json
    person_id = r_json['id']
    person_name = r_json['name']
    cur.execute('INSERT INTO people (id, name) VALUES (?, ?)', (person_id, person_name))
    db.commit()
    return "Done"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
