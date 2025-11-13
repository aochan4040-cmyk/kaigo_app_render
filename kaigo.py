# Streamlitのイメージ例
import streamlit as st
import sqlite3, datetime

conn = sqlite3.connect("kaigo.db")
c = conn.cursor()

st.title("訪問介護 作業開始登録")

作業者ID = st.text_input("作業者ID")
利用者ID = st.text_input("利用者ID")

if st.button("作業開始"):
    now = datetime.datetime.now()
    c.execute("""
        INSERT INTO 作業実施 (作業者ID, 利用者ID, 日付, 開始時刻, 作業STATUS)
        VALUES (?, ?, ?, ?, ?)
    """, (作業者ID, 利用者ID, now.date(), now.strftime("%H:%M"), "作業中"))
    conn.commit()
    st.success("作業開始を登録しました！")
