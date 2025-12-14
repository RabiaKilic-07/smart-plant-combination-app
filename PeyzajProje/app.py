import streamlit as st
import pandas as pd
from PIL import Image
import os

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Peyzaj Tasarım Asistanı", layout="wide")
st.title("🌿 Akıllı Bitki Kombinasyon Uygulaması")
st.markdown("---")

# ========================================================
# 1. VERİ TABANINI OKUMA VE HAZIRLAMA
# ========================================================
try:
    # Excel dosyasını oku
    df = pd.read_excel("bitkiler.xlsx")
    
    # Başlıkları standartlaştır (Hepsini BÜYÜK HARF yap)
    df.columns = df.columns.str.strip().str.upper()
    
except Exception as e:
    st.error(f"Excel dosyası okunamadı! Hata: {e}")
    st.stop()

# ========================================================
# 2. SÜTUN İSİMLERİ
# ========================================================
COL_AD       = "BİTKİ ADI"
COL_TUR      = "TÜR"
COL_ISIK     = "IŞIK"
COL_SU       = "SU İHTİYACI"
COL_RESIM    = "RESİM"
COL_ACIKLAMA = "AÇIKLAMA"
COL_UYUMLU   = "YANYANA DİKİLEBİLECEK BİTKİLER"

# Hata Kontrolü
gerekli_sutunlar = [COL_AD, COL_TUR, COL_ISIK, COL_SU, COL_RESIM, COL_ACIKLAMA, COL_UYUMLU]
eksik_sutunlar = [col for col in gerekli_sutunlar if col not in df.columns]

if eksik_sutunlar:
    st.error("🚨 BAŞLIK HATASI!")
    st.write("Excel dosyanızda şu başlıkları bulamadım:")
    st.code(eksik_sutunlar)
    st.write("Mevcut Sütunlar:")
    st.write(list(df.columns))
    st.stop()

# ========================================================
# 3. SOL MENÜ (FİLTRELER)
# ========================================================
st.sidebar.header("📍 Alan Özellikleri")

secenekler_isik = list(df[COL_ISIK].unique())
secilen_isik = st.sidebar.selectbox("Işık Durumu", secenekler_isik)

secenekler_su = list(df[COL_SU].unique())
secilen_su = st.sidebar.selectbox("Su İhtiyacı", secenekler_su)

secenekler_tur = list(df[COL_TUR].unique())
secilen_turler = st.sidebar.multiselect("Bitki Türü", secenekler_tur, default=secenekler_tur)

# ========================================================
# 4. FİLTRELEME MOTORU
# ========================================================
sonuc = df[
    (df[COL_ISIK] == secilen_isik) &
    (df[COL_SU] == secilen_su) &
    (df[COL_TUR].isin(secilen_turler))
]

# ========================================================
# 5. SONUÇLARI GÖSTERME
# ========================================================
if st.sidebar.button("🔍 Bitkileri Bul"):
    st.success(f"Kriterlere uygun {len(sonuc)} bitki bulundu.")
    
    if len(sonuc) == 0:
        st.warning("Bu özelliklere uygun bitki bulunamadı.")

    for index, satir in sonuc.iterrows():
        with st.container():
            col1, col2 = st.columns([1, 2])
            
            # --- SOL TARAF: RESİM ---
            with col1:
                if pd.notna(satir[COL_RESIM]):
                    resim_adi = str(satir[COL_RESIM]).strip()
                    resim_yolu = os.path.join("gorseller", resim_adi)
                    
                    if os.path.exists(resim_yolu):
                        st.image(Image.open(resim_yolu), width=300)
                    else:
                        # DETAYLI HATA MESAJI (Sorunu anlamak için)
                        st.error(f"⚠️ Resim Bulunamadı!")
                        st.write(f"Aranan Dosya: `{resim_adi}`")
                        st.caption(f"Kodun baktığı tam yol: {os.path.abspath(resim_yolu)}")
                        st.info("İPUCU: Klasör adının 'gorseller' olduğundan ve resim uzantısının (.jpg/.png) Excel'de yazılı olduğundan emin olun.")
                else:
                    st.info("Resim sütunu boş.")

            # --- SAĞ TARAF: BİLGİLER ---
            with col2:
                st.subheader(satir[COL_AD])
                st.write(f"**Tür:** {satir[COL_TUR]}")
                st.write(f"**Işık:** {satir[COL_ISIK]} | **Su:** {satir[COL_SU]}")
                
                st.write("**Genel Özellikler:**")
                st.info(satir[COL_ACIKLAMA])
                
                if pd.notna(satir[COL_UYUMLU]):
                    st.success(f"💡 **Tasarım Tavsiyesi:** Yanına **{satir[COL_UYUMLU]}** dikebilirsiniz.")
            
            st.divider()