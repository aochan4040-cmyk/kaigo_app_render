from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "super_secret_key"  # セッション用の秘密キーを設定

# --- 作業開始画面 ---
@app.route("/", methods=["GET", "POST"])
def start():
    if request.method == "POST":
        worker_id = request.form.get("worker_id")
        user_id = request.form.get("user_id")

        # 作業者名取得
        conn = sqlite3.connect("kaigo.db")
        c = conn.cursor()
        worker_name = ""
        if worker_id:
            c.execute("SELECT 作業者名 FROM 作業者マスター WHERE 作業者ID=?", (worker_id,))
            row = c.fetchone()
            worker_name = row[0] if row else ""
        
        # 利用者名・注意事項取得
        user_name = ""
        user_note = ""
        if user_id:
            c.execute("SELECT 利用者名, 注意事項 FROM 利用者マスター WHERE 利用者ID=?", (user_id,))
            row = c.fetchone()
            if row:
                user_name, user_note = row
        
        # 作業開始登録
        if request.form.get("action") == "start_work":
            start_time = datetime.now().isoformat(timespec='minutes')
            c.execute("INSERT INTO 作業実施 (作業者ID, 利用者ID, 作業開始) VALUES (?, ?, ?)",
                      (worker_id, user_id, start_time))
            conn.commit()
            conn.close()

            # セッションに保存
            session["worker_id"] = worker_id
            session["worker_name"] = worker_name
            session["user_id"] = user_id
            session["user_name"] = user_name
            session["user_note"] = user_note

            return redirect("/finish")
        
        conn.close()

    return render_template("start.html")

# --- 作業完了画面 ---
@app.route("/finish", methods=["GET", "POST"])
def finish():
    record = None
    # セッションから作業者・利用者情報取得
    worker_id = session.get("worker_id", "")
    worker_name = session.get("worker_name", "")
    user_id = session.get("user_id", "")
    user_name = session.get("user_name", "")
    user_note = session.get("user_note", "")

    conn = sqlite3.connect("kaigo.db")
    c = conn.cursor()
    
    # 最新の未完了作業レコードを取得
    if worker_id:
        c.execute("""
            SELECT 作業ID, 作業者ID, 利用者ID, 作業開始
            FROM 作業実施
            WHERE 作業者ID=? AND 作業終了 IS NULL
            ORDER BY 作業開始 DESC
            LIMIT 1
        """, (worker_id,))
        row = c.fetchone()
        if row:
            record_id, worker_id, user_id, start_time = row
            record = {"id": record_id, "worker_id": worker_id, "user_id": user_id, "start_time": start_time}

    # 作業完了登録
    if request.method == "POST" and record and request.form.get("action") == "complete":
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
        """, (end_time, *items, *memos, bp1, bp2, weight, temp, record['id']))
        conn.commit()
        conn.close()

        return render_template("complete.html", redirect_url="/")

    conn.close()
    return render_template("finish.html",
                           record=record,
                           worker_name=worker_name,
                           user_name=user_name,
                           user_note=user_note)

if __name__ == "__main__":
    app.run(debug=True)
