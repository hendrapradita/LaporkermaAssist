import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
from PIL import Image
import io
import json

st.set_page_config(page_title="Laporkerma Assistant", layout="centered", page_icon="📋")

st.title("📋 Assistant Laporkerma")
st.caption("Ekstrak data MoU scan ke format siap input di Laporkerma")

# Mengambil API Key dari Streamlit Secrets atau Sidebar
api_key = st.secrets.get("GEMINI_API_KEY", "")

if not api_key:
    api_key = st.sidebar.text_input("Masukkan Gemini API Key", type="password")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-3.5-flash')

    uploaded_file = st.file_uploader("Upload File MoU (PDF / Gambar)", type=['pdf', 'jpg', 'jpeg', 'png'])

    if uploaded_file is not None:
        if st.button("🚀 Proses & Ekstrak Data", use_container_width=True):
            with st.spinner("Menganalisis dokumen scan MoU..."):
                images = []
                try:
                    if uploaded_file.type == "application/pdf":
                        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                        for page in doc:
                            pix = page.get_pixmap(dpi=150)
                            img = Image.open(io.BytesIO(pix.tobytes()))
                            images.append(img)
                    else:
                        images.append(Image.open(uploaded_file))

                    prompt = """
                    Analisis dokumen MoU/Kerjasama berikut. Ekstrak informasi untuk formulir Laporkerma dalam format JSON terstruktur persis seperti ini:
                    {
                      "tanggal_awal": "DD/MM/YYYY",
                      "tanggal_berakhir": "DD/MM/YYYY",
                      "nomor_dokumen": "Nomor MoU lengkap",
                      "judul_kerjasama": "Judul lengkap kerjasama",
                      "deskripsi": "Ringkasan singkat cakupan atau kegiatan kerja sama",
                      "pihak_1": {
                        "nama_instansi": "Nama Universitas/Instansi",
                        "alamat": "Alamat Lengkap",
                        "penandatangan_nama": "Nama Pejabat",
                        "penandatangan_jabatan": "Jabatan Pejabat"
                      },
                      "pihak_2": {
                        "nama_instansi": "Nama Mitra/Instansi",
                        "alamat": "Alamat Lengkap",
                        "penandatangan_nama": "Nama Pejabat",
                        "penandatangan_jabatan": "Jabatan Pejabat"
                      },
                      "rekomendasi_bentuk_kegiatan": "Pilih salah satu yang paling cocok dari: [Asistensi Mengajar di Satuan Pendidikan-Kampus Merdeka, Gelar Bersama (Joint Degree), Gelar Ganda (Dual Degree), Kegiatan Wirausaha-Kampus Merdeka, Magang/ Praktik Kerja-Kampus Merdeka, Membangun Desa/KKN Tematik-Kampus Merdeka, Penelitian/ Riset-Kampus Merdeka, Proyek Kemanusiaan-Kampus Merdeka, Studi/ Proyek Independen-Kampus Merdeka, Pertukaran Pelajar-Kampus Merdeka, Lainnya]"
                    }
                    Tanggapi HANYA dengan JSON valid.
                    """

                    response = model.generate_content([prompt, *images])
                    raw_text = response.text.replace("```json", "").replace("```", "").strip()
                    data = json.loads(raw_text)

                    st.success("✅ Ekstraksi Berhasil!")
                    
                    st.subheader("📅 1. Masa Berlaku & Dokumen")
                    st.text_input("Tanggal Awal", data.get("tanggal_awal", ""))
                    st.text_input("Tanggal Berakhir", data.get("tanggal_berakhir", ""))
                    st.text_input("Nomor Dokumen", data.get("nomor_dokumen", ""))
                    
                    st.subheader("📝 2. Detail Kerjasama")
                    st.text_input("Judul Kerjasama", data.get("judul_kerjasama", ""))
                    st.text_area("Deskripsi", data.get("deskripsi", ""), height=100)
                    st.text_input("Rekomendasi Bentuk Kegiatan", data.get("rekomendasi_bentuk_kegiatan", ""))

                    st.subheader("🏢 3. Pihak 1# (Internal)")
                    p1 = data.get("pihak_1", {})
                    st.text_input("Pihak 1 - Nama Instansi", p1.get("nama_instansi", ""))
                    st.text_input("Pihak 1 - Alamat", p1.get("alamat", ""))
                    st.text_input("Pihak 1 - Penandatangan Nama", p1.get("penandatangan_nama", ""))
                    st.text_input("Pihak 1 - Penandatangan Jabatan", p1.get("penandatangan_jabatan", ""))

                    st.subheader("🤝 4. Pihak 2# (Mitra)")
                    p2 = data.get("pihak_2", {})
                    st.text_input("Pihak 2 - Nama Instansi", p2.get("nama_instansi", ""))
                    st.text_input("Pihak 2 - Alamat", p2.get("alamat", ""))
                    st.text_input("Pihak 2 - Penandatangan Nama", p2.get("penandatangan_nama", ""))
                    st.text_input("Pihak 2 - Penandatangan Jabatan", p2.get("penandatangan_jabatan", ""))

                except Exception as e:
                    st.error(f"Gagal memproses dokumen: {e}")
else:
    st.warning("Silakan masukkan Gemini API Key Anda untuk memulai.")
