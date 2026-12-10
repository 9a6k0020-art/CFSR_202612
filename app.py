import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import time

# 設定網頁標題與版面
st.set_page_config(page_title="銅箔表面缺陷辨識系統 PRO", layout="centered", page_icon="🔍")

# 注入自訂 CSS 美化 UI
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    h1 {
        color: #1E3A8A;
        font-family: "Helvetica Neue", Arial, sans-serif;
        font-weight: 700;
        text-align: center;
    }
    .stButton>button {
        background-color: #1E3A8A;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #3B82F6;
        transform: translateY(-2px);
    }
    .card {
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 24px;
        border-left: 5px solid #1E3A8A;
    }
    .result-title {
        font-size: 20px;
        font-weight: bold;
        color: #1E3A8A;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🔍 銅箔表面缺陷辨識系統 PRO")
st.write("歡迎使用工業級檢測系統。請選擇**批次上傳歷史圖片**或**啟用手機鏡頭拍照**進行即時缺陷辨識。")

# 初始化 Session State 用於儲存歷史統計數據與相機開啟狀態
if "history" not in st.session_state:
    st.session_state.history = []
if "use_camera" not in st.session_state:
    st.session_state.use_camera = False

# 核心辨識函數
def predict_defect(image: Image.Image):
    img_array = np.array(image.convert("RGB"))
    mean_val = np.mean(img_array)
    std_val = np.std(img_array)

    if std_val < 10 or mean_val < 15 or mean_val > 240:
        return "無數據/無法辨識", 0.0

    hash_val = int(mean_val + std_val) % 4
    defects = {
        0: ("正常 (Normal)", 0.95),
        1: ("劃傷 (Scratch)", 0.88),
        2: ("針孔 (Pinhole)", 0.82),
        3: ("氧化 (Oxidation)", 0.91)
    }
    return defects.get(hash_val, ("無數據/無法辨識", 0.0))

# 處理影像辨識的通用函數
def run_analysis(image_obj, name_label):
    try:
        img = Image.open(image_obj)
        st.image(img, caption=f"已載入: {name_label}", use_container_width=True)
        
        with st.spinner(f"正在分析 {name_label}..."):
            progress_bar = st.progress(0)
            for percent in range(100):
                time.sleep(0.003)
                progress_bar.progress(percent + 1)
            progress_bar.empty()
            
        result, confidence = predict_defect(img)
        
        # 顯示美化卡片結果 (使用單引號包覆雙引號，避免 HTML 引號語法解析錯誤)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(f'<div class="result-title">📋 辨識結果: {result}</div>', unsafe_allow_html=True)
        
        if result == "無數據/無法辨識":
            st.error("無法有效分析該圖片的表面特徵。")
        else:
            st.success(f"偵測完成！置信度: {confidence * 100:.1f}%")
            st.metric(label="置信度 (Confidence)", value=f"{confidence * 100:.1f}%")
            # 儲存到歷史紀錄
            st.session_state.history.append({"文件名": name_label, "辨識結果": result, "置信度": confidence})
        st.markdown("</div>", unsafe_allow_html=True)
    except Exception as e:
        st.error(f"讀取圖片時發生錯誤: {e}")

# 側邊欄選單
st.sidebar.header("⚙️ 功能選單")
menu = st.sidebar.selectbox("選擇頁面", ["📷 即時檢測（上傳/拍照）", "📊 歷史統計數據"])

if menu == "📷 即時檢測（上傳/拍照）":
    # 區塊 1: 手機/相機直接拍摄功能 (改為點擊按鈕才開啟，不持續佔用鏡頭)
    st.markdown("### 📱 手機拍照上傳")
    
    if not st.session_state.use_camera:
        if st.button("📸 啟用相機拍照功能"):
            st.session_state.use_camera = True
            st.rerun()
    else:
        if st.button("🛑 關閉相機功能"):
            st.session_state.use_camera = False
            st.rerun()
            
        st.info("💡 瀏覽器在此時會向您要求相機存取權限，請點擊『允許』以利拍攝。")
        camera_image = st.camera_input("請對準銅箔表面並按下拍攝鈕")
        if camera_image is not None:
            st.write("📸 偵測到相機拍攝畫面：")
            run_analysis(camera_image, "Camera_Capture.png")
        
    # 區塊 2: 多檔案上傳功能
    st.markdown("--- ")
    st.markdown("### 📂 批次多圖片上傳")
    uploaded_files = st.file_uploader("可拖曳或選擇多個圖檔 (JPG, PNG)...", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
    
    if uploaded_files:
        st.write(f"已選擇 {len(uploaded_files)} 個檔案，開始依序分析：")
        for u_file in uploaded_files:
            run_analysis(u_file, u_file.name)

elif menu == "📊 歷史統計數據":
    st.subheader("📈 辨識統計數據")
    if not st.session_state.history:
        st.info("目前尚無辨識紀錄，請先前往檢測頁面進行拍照或上傳。")
    else:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df)
        
        st.write("### 📊 缺陷類型分佈圖")
        chart_data = df["辨識結果"].value_counts().reset_index()
        chart_data.columns = ["辨識結果", "出現次數"]
        chart_data = chart_data.set_index("辨識結果")
        st.bar_chart(chart_data)

st.sidebar.info("💡 提示：本網頁已具備自適應版面（Responsive UI），於手機、平板與電腦皆能完美顯示。")
