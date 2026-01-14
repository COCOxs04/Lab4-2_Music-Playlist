%%writefile app.py
import streamlit as st

# --- 1. Song Class (ปรับให้เก็บข้อมูลไฟล์เสียง) ---
class Song:
    def __init__(self, title, artist, audio_data=None, file_type="audio/mp3"):
        self.title = title
        self.artist = artist
        self.audio_data = audio_data  # เก็บข้อมูล Binary ของไฟล์เพลง
        self.file_type = file_type    # เก็บประเภทไฟล์ (mp3, wav, etc.)
        self.next_song = None

    def __str__(self):
        return f"{self.title} by {self.artist}"

# --- 2. MusicPlaylist Class ---
class MusicPlaylist:
    def __init__(self):
        self.head = None
        self.current_song = None
        self.length = 0

    def add_song(self, title, artist, audio_data, file_type):
        new_song = Song(title, artist, audio_data, file_type)
        if self.head is None:
            self.head = new_song
            self.current_song = new_song
        else:
            current = self.head
            while current.next_song:
                current = current.next_song
            current.next_song = new_song
        self.length += 1
        st.success(f"เพิ่มเพลง '{title}' เรียบร้อยแล้ว!")

    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
        else:
            st.warning("ไม่มีเพลงถัดไป")

    def prev_song(self):
        if self.head is None or self.current_song == self.head:
            st.warning("อยู่ที่เพลงแรกแล้ว")
            return
        current = self.head
        while current.next_song != self.current_song:
            current = current.next_song
        self.current_song = current

# --- 3. Streamlit UI ---
st.set_page_config(layout="wide", page_title="Music Player")
st.title("🎵 MP3 Player with Linked List")

if 'playlist' not in st.session_state:
    st.session_state.playlist = MusicPlaylist()

# Sidebar: เพิ่มเพลง
st.sidebar.header("➕ เพิ่มเพลงใหม่")
new_title = st.sidebar.text_input("ชื่อเพลง")
new_artist = st.sidebar.text_input("ชื่อศิลปิน")
# แก้ไขส่วนอัปโหลดไฟล์ที่นี่
uploaded_file = st.sidebar.file_uploader("เลือกไฟล์เพลง", type=["mp3", "wav", "ogg"])

if st.sidebar.button("Add to Playlist"):
    if new_title and new_artist and uploaded_file:
        # อ่านข้อมูลไฟล์เป็น Byte
        audio_bytes = uploaded_file.read()
        st.session_state.playlist.add_song(new_title, new_artist, audio_bytes, uploaded_file.type)
    else:
        st.sidebar.error("กรุณากรอกข้อมูลและเลือกไฟล์ให้ครบ")

# Layout แบ่งหน้าจอ
left_col, right_col = st.columns([1, 1.5])

with left_col:
    st.header("📋 รายการเพลง")
    current = st.session_state.playlist.head
    if not current:
        st.write("เพลย์ลิสต์ว่างเปล่า")
    else:
        idx = 1
        while current:
            # ใส่เครื่องหมาย 🎧 หน้าเพลงที่กำลังเล่นอยู่
            prefix = "🎧 " if current == st.session_state.playlist.current_song else f"{idx}. "
            st.write(f"{prefix} **{current.title}** - {current.artist}")
            current = current.next_song
            idx += 1

with right_col:
    st.header("📻 กำลังเล่น")
    current_play = st.session_state.playlist.current_song
    if current_play and current_play.audio_data:
        st.subheader(f"{current_play.title}")
        st.write(f"ศิลปิน: {current_play.artist}")

        # --- ส่วนสำคัญ: ตัวเล่นเพลง ---
        st.audio(current_play.audio_data, format=current_play.file_type)

        # ปุ่มควบคุม
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("⏪ Previous"):
                st.session_state.playlist.prev_song()
                st.rerun()
        with c3:
            if st.button("⏩ Next"):
                st.session_state.playlist.next_song()
                st.rerun()
    else:
        st.info("ยังไม่มีเพลงที่เลือกเล่น")