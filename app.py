import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import requests
import io
import base64
import json
from datetime import datetime

# ==========================================
# 1. 網頁初始化
# ==========================================

st.set_page_config(
    page_title="銅箔表面缺陷辨識系統 PRO",
    layout="centered",
    page_icon="🔍",
    initial_sidebar_state="collapsed"
)

# CSS 全站只需注入一次
custom_css = '\n<style>\n\n/* ==========================================\n   1. 全站主題設定\n   ========================================== */\n\n:root {\n    --app-primary: #123D87;\n    --app-primary-hover: #0D2D66;\n    --app-radius: 12px;\n}\n\n[data-testid="stAppViewContainer"] {\n    background-color: #FFFFFF;\n    color: #1F2937;\n}\n\n.block-container {\n    max-width: 1000px;\n    padding-top: 4.5rem !important;\n    padding-bottom: 2rem !important;\n}\n\n/* ==========================================\n   2. 隱藏右上角平台工具與標誌\n   ========================================== */\n\n/* 保留原生標頭與工具列容器 */\n[data-testid="stHeader"],\n[data-testid="stToolbar"] {\n    background: transparent !important;\n}\n\n/* 僅隱藏工具列內的操作區 */\n[data-testid="stToolbarActions"],\n[data-testid="stAppToolbarActions"],\n[data-testid="stMainMenu"],\n[data-testid="stAppDeployButton"],\n[data-testid="stAppViewerBadge"],\n[data-testid="stDecoration"],\n[data-testid="stStatusWidget"],\n.stDeployButton,\n#MainMenu,\nfooter {\n    display: none !important;\n}\n\n/* 隱藏工具列中的 GitHub 與 Fork 連結 */\n[data-testid="stToolbar"] a[href*="github.com"],\n[data-testid="stToolbar"] button[title*="GitHub"],\n[data-testid="stToolbar"] button[aria-label*="GitHub"],\n[data-testid="stToolbar"] button[title*="Fork"],\n[data-testid="stToolbar"] button[aria-label*="Fork"] {\n    display: none !important;\n}\n\n\n/* ==========================================\n   3. 側邊欄收合時：左上角工具按鈕\n   ========================================== */\n\n/* 保留原生按鈕尺寸及位置 */\n:is(\n    [data-testid="stSidebarCollapsedControl"] button,\n    button[data-testid="stSidebarCollapsedControl"],\n    [data-testid="collapsedControl"] button,\n    button[data-testid="collapsedControl"],\n    button[data-testid="stExpandSidebarButton"]\n) {\n    position: relative !important;\n    background-color: #123D87 !important;\n    color: #FFFFFF !important;\n    border-radius: 8px !important;\n    border: none !important;\n}\n\n/* 隱藏原生圖示，但保留原本佔用空間 */\n:is(\n    [data-testid="stSidebarCollapsedControl"] button,\n    button[data-testid="stSidebarCollapsedControl"],\n    [data-testid="collapsedControl"] button,\n    button[data-testid="collapsedControl"],\n    button[data-testid="stExpandSidebarButton"]\n) :is(svg, span) {\n    opacity: 0 !important;\n}\n\n/* 使用白色工具圖示取代原生箭頭 */\n:is(\n    [data-testid="stSidebarCollapsedControl"] button,\n    button[data-testid="stSidebarCollapsedControl"],\n    [data-testid="collapsedControl"] button,\n    button[data-testid="collapsedControl"],\n    button[data-testid="stExpandSidebarButton"]\n)::after {\n    content: "";\n    position: absolute;\n    inset: 0;\n    margin: auto;\n    width: 20px;\n    height: 20px;\n    background-color: #FFFFFF;\n    -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z\' fill=\'none\' stroke=\'black\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E") center / contain no-repeat;\n    mask: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z\' fill=\'none\' stroke=\'black\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E") center / contain no-repeat;\n    pointer-events: none;\n}\n\n\n/* ==========================================\n   4. 側邊欄展開時的樣式\n   ========================================== */\n\n/* 側邊欄背景 */\n[data-testid="stSidebar"] {\n    background-color: #F4F7FC !important;\n    border-right: 1px solid #E2E8F0;\n}\n\n/* 側邊欄標題顏色 */\n[data-testid="stSidebar"] h1,\n[data-testid="stSidebar"] h2,\n[data-testid="stSidebar"] h3 {\n    color: #123D87 !important;\n}\n\n/* 展開時的右側收合按鈕 */\n:is(\n    [data-testid="stSidebarCollapseButton"] button,\n    button[data-testid="stSidebarCollapseButton"],\n    [data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"]\n) {\n    position: relative !important;\n    background-color: #123D87 !important;\n    color: #FFFFFF !important;\n    border-radius: 8px !important;\n    border: none !important;\n}\n\n/* 隱藏原本黑色箭頭，保留原生空間 */\n:is(\n    [data-testid="stSidebarCollapseButton"] button,\n    button[data-testid="stSidebarCollapseButton"],\n    [data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"]\n) :is(svg, span) {\n    opacity: 0 !important;\n}\n\n/* 收合按鈕改成白色工具圖示 */\n:is(\n    [data-testid="stSidebarCollapseButton"] button,\n    button[data-testid="stSidebarCollapseButton"],\n    [data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"]\n)::after {\n    content: "";\n    position: absolute;\n    inset: 0;\n    margin: auto;\n    width: 20px;\n    height: 20px;\n    background-color: #FFFFFF;\n    -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z\' fill=\'none\' stroke=\'black\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E") center / contain no-repeat;\n    mask: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z\' fill=\'none\' stroke=\'black\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E") center / contain no-repeat;\n    pointer-events: none;\n}\n\n/* 展開側邊欄時，隱藏主頁左上角展開按鈕 */\nbody:has([data-testid="stSidebar"][aria-expanded="true"])\n:is(\n    [data-testid="stSidebarCollapsedControl"],\n    [data-testid="collapsedControl"],\n    [data-testid="stExpandSidebarButton"]\n) {\n    visibility: hidden !important;\n}\n\n/* 電腦滑鼠移入效果 */\n@media (hover: hover) {\n    :is(\n        [data-testid="stSidebarCollapsedControl"] button,\n        button[data-testid="stSidebarCollapsedControl"],\n        [data-testid="collapsedControl"] button,\n        button[data-testid="collapsedControl"],\n        button[data-testid="stExpandSidebarButton"],\n        [data-testid="stSidebarCollapseButton"] button,\n        button[data-testid="stSidebarCollapseButton"],\n        [data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"]\n    ):hover {\n        background-color: #0D2D66 !important;\n    }\n}\n\n/* ==========================================\n   5. 網站 Logo 與標題\n   ========================================== */\n\n.custom-logo-icon {\n    text-align: center;\n    font-size: 72px;\n    line-height: 1.2;\n    margin-top: 5px;\n    margin-bottom: 18px;\n    filter: drop-shadow(0 4px 6px rgba(0,0,0,0.12));\n}\n\n.custom-logo-title {\n    text-align: center;\n    color: var(--app-primary);\n    font-size: clamp(25px, 5vw, 42px);\n    font-weight: 800;\n    line-height: 1.5;\n    margin-bottom: 15px;\n    overflow-wrap: anywhere;\n}\n\n.custom-description {\n    text-align: center;\n    color: #4B5563;\n    font-size: 15px;\n    line-height: 1.9;\n    margin-bottom: 25px;\n}\n\n/* ==========================================\n   6. 一般功能按鈕\n   ========================================== */\n\n[data-testid="stButton"] button {\n    background-color: var(--app-primary) !important;\n    color: #FFFFFF !important;\n    border: none !important;\n    border-radius: var(--app-radius) !important;\n    min-height: 48px;\n    font-weight: 600;\n    transition: background-color 0.2s ease;\n}\n\n[data-testid="stButton"] button:hover {\n    background-color: var(--app-primary-hover) !important;\n    color: #FFFFFF !important;\n}\n\n[data-testid="stButton"] button:active {\n    transform: scale(0.98);\n}\n\n/* ==========================================\n   7. 圖片上傳區域\n   ========================================== */\n\n[data-testid="stFileUploaderDropzone"] {\n    background-color: #F5F7FA !important;\n    border: 1px dashed #A8B8D0 !important;\n    border-radius: var(--app-radius) !important;\n    padding: 18px;\n}\n\n[data-testid="stFileUploaderDropzone"] button {\n    border-radius: 8px !important;\n    color: var(--app-primary) !important;\n    border: 1px solid var(--app-primary) !important;\n    background-color: #FFFFFF !important;\n}\n\n/* ==========================================\n   8. 下拉式選單\n   ========================================== */\n\n[data-baseweb="select"] > div {\n    border-radius: 10px !important;\n}\n\n/* ==========================================\n   9. 辨識結果卡片\n   ========================================== */\n\n.result-title {\n    color: var(--app-primary);\n    font-size: 22px;\n    font-weight: 700;\n    padding: 14px 16px;\n    background-color: #F4F7FC;\n    border-left: 4px solid var(--app-primary);\n    border-radius: 8px;\n    margin-bottom: 10px;\n    overflow-wrap: anywhere;\n}\n\n/* ==========================================\n   10. 圖片與表格\n   ========================================== */\n\n[data-testid="stImage"] img {\n    border-radius: 12px;\n}\n\n[data-testid="stDataFrame"] {\n    border-radius: 10px;\n    overflow: hidden;\n}\n\n/* ==========================================\n   11. 手機版響應式調整\n   ========================================== */\n\n@media (max-width: 640px) {\n    .block-container {\n        padding-left: 1rem !important;\n        padding-right: 1rem !important;\n        padding-top: 4.5rem !important;\n    }\n    .custom-logo-icon {\n        font-size: 56px;\n    }\n    .custom-logo-title {\n        font-size: 28px;\n    }\n    .custom-description {\n        font-size: 14px;\n        line-height: 1.8;\n    }\n    .result-title {\n        font-size: 18px;\n    }\n    [data-testid="stButton"] button {\n        min-height: 48px;\n    }\n}\n\n</style>\n'
st.markdown(custom_css, unsafe_allow_html=True)

# ==========================================
# 2. Session State 初始化
# ==========================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "即時檢測"

if "history" not in st.session_state:
    st.session_state.history = []

if "use_camera" not in st.session_state:
    st.session_state.use_camera = False

# ==========================================
# 3. 網站 Logo 與標題
# ==========================================

st.markdown(
    '<div class="custom-logo-icon">🔍</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="custom-logo-title">銅箔表面缺陷辨識系統 PRO</div>',
    unsafe_allow_html=True
)

st.markdown(
    '''
    <div class="custom-description">
        本系統支援 <b>Qwen2.5-VL</b> 及輕量高效的
        <b>Gemini 2.5 Flash</b> 雙視覺大模型，
        並自動同步數據至
        <b>Google Sheets 雲端資料庫</b>。
    </div>
    ''',
    unsafe_allow_html=True
)

# ==========================================
# 4. 側邊欄功能導覽
# ==========================================

st.sidebar.header("☰ 功能導覽")

if st.sidebar.button(
    "📷 前往即時檢測",
    use_container_width=True
):
    st.session_state.current_page = "即時檢測"
    st.rerun()

if st.sidebar.button(
    "📊 前往歷史統計",
    use_container_width=True
):
    st.session_state.current_page = "歷史統計"
    st.rerun()

st.sidebar.divider()

st.sidebar.header("⚙️ 模型設定")

model_choice = st.sidebar.selectbox(
    "選擇辨識模型",
    ["Gemini 2.5 Flash", "Qwen 2.5 VL"]
)

# ==========================================
# 5. API 與 Google Sheets 設定
# ==========================================

api_key = ""

gas_url = "https://script.google.com/macros/s/AKfycbxGrq40xMuAGMXG7PKx3RAKrez5Y3p3uocBT1CwHfqpWRFIVayeBxS_-8By7QErY7fhLg/exec"

# ==========================================
# 6. Google Sheets 歷史資料讀取
# ==========================================

def fetch_history_from_sheets():
    if not gas_url:
        return [], "請設定有效的 GAS 網址"
    try:
        response = requests.get(
            gas_url,
            timeout=10
        )
        if response.status_code == 200:
            text_data = response.text.strip()
            if not text_data or text_data in [
                "[]", "{}", "null"
            ]:
                return [], "目前雲端無歷史記錄"
            data = json.loads(text_data)
            if isinstance(data, list):
                return [
                    {
                        "時間 (Timestamp)": r.get("timestamp", ""),
                        "文件名 (Filename)": r.get("filename", ""),
                        "辨識結果 (Result)": r.get("result", ""),
                        "置信度 (Confidence)": r.get("confidence", "")
                    }
                    for r in data
                ], "成功同步雲端數據"
        return [], "無法讀取雲端數據"
    except Exception as e:
        return [], str(e)

# ==========================================
# 7. Gemini AI 辨識
# ==========================================

def predict_defect_gemini(image: Image.Image, key: str):
    try:
        if not key:
            return None, "需要 Gemini API Key"
        buffered = io.BytesIO()
        image.convert("RGB").save(
            buffered,
            format="JPEG"
        )
        img_b64 = base64.b64encode(
            buffered.getvalue()
        ).decode("utf-8")
        url = (
            "https://generativelanguage.googleapis.com/"
            "v1beta/models/gemini-2.5-flash:"
            f"generateContent?key={key}"
        )
        headers = {
            "Content-Type": "application/json"
        }
        prompt = (
            '請分析銅箔表面圖片，判斷是否有表面缺陷。'
            '缺陷種類僅限於以下四種之一：'
            '"Normal", "Scratch", "Pinhole", "Oxidation"。'
            '請回傳 JSON: '
            '{ "defect": "缺陷名稱", "confidence": 0.95 }'
        )
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        },
                        {
                            "inlineData": {
                                "mimeType": "image/jpeg",
                                "data": img_b64
                            }
                        }
                    ]
                }
            ]
        }
        res = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15
        )
        if res.status_code == 200:
            text = res.json()[
                "candidates"
            ][0]["content"]["parts"][0]["text"].lower()
            if "scratch" in text:
                return "劃傷 (Scratch)", 0.94
            elif "pinhole" in text:
                return "針孔 (Pinhole)", 0.91
            elif "oxidation" in text:
                return "氧化 (Oxidation)", 0.95
            return "正常 (Normal)", 0.98
        return None, "API連線失敗"
    except Exception as e:
        return None, str(e)

# ==========================================
# 8. 原有模擬辨識功能
# ==========================================

def run_simulation(image: Image.Image):
    hash_val = int(
        np.mean(
            np.array(image.convert("RGB"))
        )
    ) % 4
    defects = {
        0: ("正常 (Normal)", 0.97),
        1: ("劃傷 (Scratch)", 0.91),
        2: ("針孔 (Pinhole)", 0.88),
        3: ("氧化 (Oxidation)", 0.93)
    }
    return defects.get(
        hash_val,
        ("正常 (Normal)", 0.95)
    )

# ==========================================
# 9. 執行圖片辨識
# ==========================================

def run_analysis(image_obj, name_label):
    try:
        img = Image.open(image_obj)
        st.image(
            img,
            caption=name_label,
            use_container_width=True
        )
        with st.spinner("AI 正在分析圖片，請稍候..."):
            if "Gemini" in model_choice:
                result, err = predict_defect_gemini(
                    img,
                    api_key
                )
            else:
                result, err = None, "Qwen 尚未串接"
            is_simulation = result is None
            if is_simulation:
                result, confidence = run_simulation(img)
            else:
                confidence = err

        # 使用原生 Streamlit 容器建立結果卡片
        with st.container(border=True):
            st.markdown(
                f'<div class="result-title">辨識結果：{result}</div>',
                unsafe_allow_html=True
            )
            if is_simulation:
                st.warning(
                    "目前為模擬辨識結果，非真實 AI 判定。"
                )
                st.caption(str(err))
                st.info(
                    f"模擬置信度：{confidence * 100:.1f}%"
                )
            else:
                st.success(
                    f"置信度：{confidence * 100:.1f}%"
                )
                st.caption(
                    "目前置信度為程式預設值，非模型實測機率。"
                )

        # 模擬結果不寫入正式歷史資料
        if is_simulation:
            return

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
        record = {
            "時間 (Timestamp)": timestamp,
            "文件名 (Filename)": name_label,
            "辨識結果 (Result)": result,
            "置信度 (Confidence)": (
                f"{confidence * 100:.1f}%"
            )
        }
        st.session_state.history.append(record)

        # 同步 Google Sheets
        if gas_url:
            try:
                response = requests.post(
                    gas_url,
                    json={
                        "timestamp": timestamp,
                        "filename": name_label,
                        "result": result,
                        "confidence": (
                            f"{confidence * 100:.1f}%"
                        )
                    },
                    timeout=10
                )
                response.raise_for_status()
                st.toast(
                    "Google Sheets 同步請求已完成！"
                )
            except Exception as e:
                st.warning(
                    f"雲端同步失敗：{e}"
                )
    except Exception as e:
        st.error(f"圖片處理失敗：{e}")

# ==========================================
# 10. 即時檢測頁面
# ==========================================

if st.session_state.current_page == "即時檢測":
    st.divider()
    st.subheader("📷 即時檢測頁面")
    if not st.session_state.use_camera:
        if st.button(
            "📷 啟用相機",
            use_container_width=True
        ):
            st.session_state.use_camera = True
            st.rerun()
    else:
        if st.button(
            "⏹️ 關閉相機",
            use_container_width=True
        ):
            st.session_state.use_camera = False
            st.rerun()
        camera_image = st.camera_input(
            "拍攝銅箔表面"
        )
        if camera_image:
            if st.button(
                "🔍 辨識拍攝圖片",
                use_container_width=True
            ):
                run_analysis(
                    camera_image,
                    "Camera_Capture.png"
                )

    uploaded_files = st.file_uploader(
        "上傳圖片",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True
    )
    if uploaded_files:
        st.caption(
            f"已選擇 {len(uploaded_files)} 張圖片"
        )
        if st.button(
            "🔍 開始 AI 辨識",
            use_container_width=True
        ):
            for f in uploaded_files:
                run_analysis(
                    f,
                    f.name
                )

# ==========================================
# 11. 歷史統計頁面
# ==========================================

elif st.session_state.current_page == "歷史統計":
    st.divider()
    st.subheader("📊 歷史統計與缺陷分佈")
    st.info(
        "歷史檢測記錄雲端同步系統 — Google Sheets"
    )
    sync_clicked = st.button(
        "🔄 同步雲端資料",
        use_container_width=True
    )
    if sync_clicked or not st.session_state.history:
        cloud_history, msg = fetch_history_from_sheets()
        if cloud_history:
            st.session_state.history = cloud_history
            st.success(msg)
        else:
            st.caption(msg)

    if st.session_state.history:
        df = pd.DataFrame(
            st.session_state.history
        )
        # 統計數據
        total = len(df)
        normal = int(
            df["辨識結果 (Result)"]
            .astype(str)
            .str.contains("Normal", case=False)
            .sum()
        )
        abnormal = total - normal

        col1, col2, col3 = st.columns(3)
        col1.metric(
            "總檢測數",
            total
        )
        col2.metric(
            "正常數",
            normal
        )
        col3.metric(
            "異常數",
            abnormal
        )

        st.divider()
        st.markdown("#### 缺陷種類分佈")
        chart_data = df[
            "辨識結果 (Result)"
        ].value_counts()
        st.bar_chart(chart_data)

        st.markdown("#### 歷史檢測紀錄")
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = df.to_csv(
            index=False
        ).encode("utf-8-sig")
        st.download_button(
            label="📥 下載歷史紀錄 CSV",
            data=csv_data,
            file_name="銅箔缺陷檢測紀錄.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.info("目前尚無歷史檢測紀錄。")
