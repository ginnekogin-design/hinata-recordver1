import streamlit as st
from datetime import datetime
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="ひなた記録 Ver.1", page_icon="☀️", layout="centered")

DATA_DIR = Path("data")
AUDIO_DIR = DATA_DIR / "audio"
DATA_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)
LOG_FILE = DATA_DIR / "record_log.csv"

for key, value in {
    "staff_name": "",
    "current_start": "",
    "current_end": "",
    "saved_audio_path": "",
    "draft": "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def safe_filename(text):
    text = text or "blank"
    for mark in ["/", "\\", ":", "*", "?", '"', "<", ">", "|", " "]:
        text = text.replace(mark, "_")
    return text

def save_log(row):
    if LOG_FILE.exists():
        df = pd.read_csv(LOG_FILE)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])
    df.to_csv(LOG_FILE, index=False, encoding="utf-8-sig")

st.title("☀️ ひなた記録 Ver.1")
st.caption("支援後に録音して、記録案とCSVを残す試作版です。")

with st.expander("職員名の設定", expanded=not bool(st.session_state.staff_name)):
    staff_name = st.text_input("職員名", value=st.session_state.staff_name, placeholder="例：小久保")
    if st.button("職員名を保存", use_container_width=True):
        st.session_state.staff_name = staff_name.strip()
        st.success(f"{st.session_state.staff_name} さんで保存しました")

st.divider()
st.subheader("支援情報")

user_name = st.text_input("利用者名", placeholder="例：長田様")
service_type = st.selectbox("種別", ["居宅", "同行", "通院介助", "移動支援", "研修", "その他"])

col1, col2 = st.columns(2)
with col1:
    if st.button("▶ 開始", use_container_width=True):
        st.session_state.current_start = now_text()
        st.success(f"開始：{st.session_state.current_start}")
with col2:
    if st.button("■ 終了", use_container_width=True):
        st.session_state.current_end = now_text()
        st.success(f"終了：{st.session_state.current_end}")

st.info(f"開始：{st.session_state.current_start or '未入力'}　終了：{st.session_state.current_end or '未入力'}")

st.divider()
st.subheader("🎙 録音")
st.caption("スマホの場合、ブラウザのマイク許可が必要です。録音後に保存ボタンを押してください。")

audio_value = st.audio_input("報告を録音")
if audio_value is not None:
    st.audio(audio_value)
    if st.button("録音データを保存", use_container_width=True):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{safe_filename(st.session_state.staff_name)}_{safe_filename(user_name)}.wav"
        audio_path = AUDIO_DIR / filename
        with open(audio_path, "wb") as f:
            f.write(audio_value.getbuffer())
        st.session_state.saved_audio_path = str(audio_path)
        st.success(f"録音を保存しました：{filename}")

if st.session_state.saved_audio_path:
    st.caption(f"保存済み録音：{st.session_state.saved_audio_path}")

st.divider()
st.subheader("報告メモ")
st.caption("Ver.1では、録音の文字起こしはまだ未実装です。必要な内容をメモ欄に入力できます。")

memo = st.text_area("報告内容", placeholder="例：買い物同行。体調変化なし。交通費260円。", height=150)

col3, col4 = st.columns(2)
with col3:
    if st.button("記録案を作成", type="primary", use_container_width=True):
        st.session_state.draft = f"""【支援記録案】
担当：{st.session_state.staff_name}
利用者：{user_name}
種別：{service_type}
開始：{st.session_state.current_start}
終了：{st.session_state.current_end}
録音ファイル：{st.session_state.saved_audio_path}

【報告内容】
{memo}

【記録文】
{user_name}の{service_type}を実施。
{memo}
"""
with col4:
    if st.button("入力をリセット", use_container_width=True):
        st.session_state.current_start = ""
        st.session_state.current_end = ""
        st.session_state.saved_audio_path = ""
        st.session_state.draft = ""
        st.rerun()

if st.session_state.draft:
    st.text_area("記録案", value=st.session_state.draft, height=260)
    if st.button("保存", use_container_width=True):
        save_log({
            "保存日時": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "担当": st.session_state.staff_name,
            "利用者": user_name,
            "種別": service_type,
            "開始": st.session_state.current_start,
            "終了": st.session_state.current_end,
            "録音ファイル": st.session_state.saved_audio_path,
            "報告メモ": memo,
            "記録案": st.session_state.draft,
        })
        st.success("保存しました")

st.divider()
st.subheader("管理者用：保存済みログ")

if LOG_FILE.exists():
    df = pd.read_csv(LOG_FILE)
    st.dataframe(df.tail(20), use_container_width=True)
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button("CSVをダウンロード", data=csv.encode("utf-8-sig"), file_name="hinata_record_log.csv", mime="text/csv", use_container_width=True)
else:
    st.caption("まだ保存された記録はありません。")
