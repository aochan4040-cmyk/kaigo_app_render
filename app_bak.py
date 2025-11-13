from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# --- DB初期化 ---
def init_db():
    conn = sqlite3.connect("kaigo.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS 作業実施 (
        作業ID INTEGER PRIMARY KEY AUTOINCREMENT,
        作業者ID TEXT,
        利用者ID TEXT,
        作業開始 TEXT,
        作業終了 TEXT,
        作業項目1 INTEGER,
        作業項目2 INTEGER,
        作業項目3 INTEGER,
        作業項目4 INTEGER,
        作業項目5 INTEGER,
        作業項目6 INTEGER,
        作業項目7 INTEGER,
        作業項目8 INTEGER,
        作業項目9 INTEGER,
        作業項目10 INTEGER,
        作業項目11 INTEGER,
        作業項目12 INTEGER,
        作業項目13 INTEGER,
        作業項目14 INTEGER,
        作業項目15 INTEGER,
        作業項目16 INTEGER,
        作業項目17 INTEGER,
        作業項目18 INTEGER,
        作業項目19 INTEGER,
        作業項目20 INTEGER,
        メモ1 TEXT,
        メモ2 TEXT,
        メモ3 TEXT,
        メモ4 TEXT,
        メモ5 TEXT,
        血圧上 INTEGER,
        血圧下 INTEGER,
        体重 REAL,
        体温 REAL
    )
    """)
    conn.commit()
    conn.close()

init_db()

# --- 作業開始画面 ---
@app.route("/", methods=["GET", "POST"])
def start():
    worker_name = ""
    user_name = ""
    user_note = ""
    
    if request.method == "POST":
        conn = sqlite3.connect("kaigo.db")
        c = conn.cursor()
        
        # 作業者ID入力後に名前取得
        worker_id = request.form.get("worker_id")
        if worker_id:
            c.execute("SELECT 作業者名 FROM 作業者マスター WHERE 作業者ID=?", (worker_id,))
            row = c.fetchone()
            if row:
                worker_name = row[0]
        
        # 利用者ID入力後に名前と注意事項取得
        user_id = request.form.get("user_id")
        if user_id:
            c.execute("SELECT 利用者名, 注意事項 FROM 利用者マスター WHERE 利用者ID=?", (user_id,))
            row = c.fetchone()
            if row:
                user_name = row[0]
                user_note = row[1]

        # 作業開始登録
        if request.form.get("action") == "start_work":
            start_time = datetime.now().isoformat(timespec='minutes')
            c.execute("INSERT INTO 作業実施 (作業者ID, 利用者ID, 作業開始) VALUES (?, ?, ?)",
                      (worker_id, user_id, start_time))
            conn.commit()
            conn.close()
            return redirect("/finish")
        
        conn.close()
    
    return render_template("start.html",
                           worker_name=worker_name,
                           user_name=user_name,
                           user_note=user_note)

# --- 作業完了画面 ---
@app.route("/finish", methods=["GET", "POST"])
def finish():
    record = None
    worker_name = ""
    user_name = ""
    user_note = ""
    
    if request.method == "POST":
        worker_id = request.form.get("worker_id")
        conn = sqlite3.connect("kaigo.db")
        c = conn.cursor()
        
        # 最新の未完了作業レコードを取得
        c.execute("""
            SELECT 作業実施.作業ID, 作業者ID, 利用者ID, 作業開始
            FROM 作業実施
            WHERE 作業者ID=? AND 作業終了 IS NULL
            ORDER BY 作業開始 DESC
            LIMIT 1
        """, (worker_id,))
        row = c.fetchone()
        
        if row:
            record_id, worker_id, user_id, start_time = row
            record = {"id": record_id, "worker_id": worker_id, "user_id": user_id, "start_time": start_time}
            
            # 作業者名取得
            c.execute("SELECT 作業者名 FROM 作業者マスター WHERE 作業者ID=?", (worker_id,))
            r = c.fetchone()
            worker_name = r[0] if r else ""
            
            # 利用者名・注意事項取得
            c.execute("SELECT 利用者名, 注意事項 FROM 利用者マスター WHERE 利用者ID=?", (user_id,))
            r = c.fetchone()
            if r:
                user_name, user_note = r
        
        # 作業完了登録
        if record and request.form.get("action") == "complete":
            # 作業項目・メモ・バイタル取得
            items = [1 if request.form.get(f"item{i}") else 0 for i in range(1, 21)]
            memos = [request.form.get(f"memo{i}", "") for i in range(1, 6)]
            bp1 = request.form.get("bp1", 0)
            bp2 = request.form.get("bp2", 0)
            weight = request.form.get("weight", 0)
            temp = request.form.get("temp", 0)
            end_time = datetime.now().isoformat(timespec='minutes')
            
            c.execute(f"""
                UPDATE 作業実施 SET
                    作業終了=?,
                    {', '.join([f'作業項目{i}=?' for i in range(1,21)])},
                    メモ1=?, メモ2=?, メモ3=?, メモ4=?, メモ5=?,
                    血圧上=?, 血圧下=?, 体重=?, 体温=?
                WHERE 作業ID=?
            """, (end_time, *items, *memos, bp1, bp2, weight, temp, record_id))
            conn.commit()
            conn.close()
            return "作業完了を登録しました！"
        
        conn.close()
    
    return render_template("finish.html",
                           record=record,
                           worker_name=worker_name,
                           user_name=user_name,
                           user_note=user_note)

if __name__ == "__main__":
    app.run(debug=True)
