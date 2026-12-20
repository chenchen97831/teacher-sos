
import streamlit as st
import json
import urllib.request
from google import genai
from google.genai import types

# ==============================
# 網頁基本設定
# ==============================
st.set_page_config(
    page_title="教師家長通知急救站",
    page_icon="🦔",
    layout="centered"
)

# ==============================
# Gemini API 設定
# ==============================
MODEL_NAME = "gemini-3.8-flash"
def test_gemini_connection():
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        return "找不到 GEMINI_API_KEY"

    url = "https://generativelanguage.googleapis.com/v1beta/models"

    request = urllib.request.Request(
        url,
        headers={"x-goog-api-key": api_key}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

            models = [
                model["name"]
                for model in data.get("models", [])
                if "generateContent" in model.get("supportedGenerationMethods", [])
            ]

            return "連線成功！可用模型：" + ", ".join(models[:10])

    except Exception as e:
        return f"連線失敗：{e}"
        if st.sidebar.button("🔍 測試 Gemini API 連線"):
    with st.spinner("正在測試 API 連線..."):
        result = test_gemini_connection()
    st.sidebar.info(result)
SYSTEM_PROMPT = """
你是一位熟悉臺灣國小教育現場的教師溝通文字助理。
你的任務是協助教師撰寫家長通知、學生事件說明及親師溝通文字。

請遵守以下原則：
1. 使用臺灣繁體中文及自然、清楚、有禮貌的語氣。
2. 保留教師原本提供的事實與意思，不任意改變。
3. 不得自行編造日期、時間、地點、人物、原因或處理結果。
4. 資訊不足時，使用【請補充】標示，不要自行猜測。
5. 學生事件應客觀中立，不責怪學生、家長或其他人。
6. 不擅自加入教師未提供的承諾。
7. 優先提供可直接複製使用的完整文字。
8. 不要輸出冗長的分析過程。
"""

def generate_text(prompt):
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        st.error("尚未設定 Gemini API Key，請稍後完成部署設定。")
        return None

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )

        return response.text

    except Exception as e:
        st.error(f"生成失敗，請稍後再試。錯誤訊息：{e}")
        return None


# ==============================
# 網頁標題
# ==============================
st.title("🦔 教師家長通知急救站")
st.subheader("老師負責教學，通知交給 AI！")

st.write(
    "家長通知寫不完？突發事件不知道怎麼說？"
    "讓 AI 幫你把教師口語轉換成清楚、得體的親師溝通文字。"
)

st.divider()

# ==============================
# 四大功能
# ==============================
function = st.radio(
    "📌 今天需要哪一種急救？",
    [
        "📢 通知急救",
        "📝 事件回報",
        "💬 語氣轉換",
        "🦔 老師碎念翻譯機"
    ],
    horizontal=False
)

st.divider()

# ==============================
# 功能說明與輸入
# ==============================
if function == "📢 通知急救":
    st.subheader("📢 家長通知小幫手")
    st.caption("活動、考試、繳交提醒，快速整理成 LINE 通知。")
    user_input = st.text_area(
        "請輸入通知重點",
        placeholder="例如：下週三戶外教育，穿運動服、帶水壺、帽子及健保卡。",
        height=180
    )
    task = "請將以下資訊整理成適合國小家長 LINE 群組的通知，條理清楚、親切有禮貌。"

elif function == "📝 事件回報":
    st.subheader("📝 學生事件說明小幫手")
    st.caption("協助教師客觀描述事件經過及處理情形。")
    user_input = st.text_area(
        "請描述事件經過",
        placeholder="例如：學生下課時在遊樂器材附近跌倒，經同學通知後，老師協助前往健康中心處理。",
        height=180
    )
    task = "請將以下內容整理成給家長的學生事件說明，客觀中立，清楚交代已知經過及處理情形。不得自行補充未提供的事實。"

elif function == "💬 語氣轉換":
    st.subheader("💬 文字語氣調整")
    st.caption("保留原意，讓文字更自然、更得體。")
    user_input = st.text_area(
        "請貼上想修改的文字",
        placeholder="例如：請家長記得讓孩子帶作業，不要每天都忘記。",
        height=180
    )
    tone = st.selectbox(
        "請選擇希望的語氣",
        ["親切溫暖", "正式專業", "委婉客氣", "簡潔明確"]
    )
    task = f"請將以下文字改寫為「{tone}」的語氣，保留原意，不增加未提供的資訊。"

else:
    st.subheader("🦔 老師碎念翻譯機")
    st.caption("把老師心裡的 OS，翻譯成家長看得懂的溫柔提醒。")
    user_input = st.text_area(
        "老師，請放心說出你的心聲……",
        placeholder="例如：講了好幾次還是不帶作業，真的快被氣笑了！",
        height=180
    )
    task = "請將教師較口語、直接或帶有情緒的提醒，轉換成尊重、溫暖、清楚且適合親師溝通的文字。保留原本要表達的重點，不責備、不嘲諷。"

# ==============================
# 生成按鈕
# ==============================
if st.button("✨ 啟動 AI 急救！", type="primary", use_container_width=True):
    if not user_input.strip():
        st.warning("請先輸入內容，AI 才能開始急救喔！")
    else:
        with st.spinner("AI 老師正在努力整理文字……"):
            prompt = f"{task}\n\n教師提供的內容：\n{user_input}"
            result = generate_text(prompt)

            if result:
                st.session_state["generated_result"] = result

# ==============================
# 顯示生成結果
# ==============================
if st.session_state.get("generated_result"):
    st.divider()
    st.subheader("🎉 急救完成！")

    st.text_area(
        "以下是 AI 整理後的文字，可直接複製或自行修改：",
        value=st.session_state["generated_result"],
        height=260
    )

    st.caption("小提醒：送出前，請老師再次確認日期、時間及事件內容是否正確。")

    if st.button("🗑️ 清除結果"):
        del st.session_state["generated_result"]
        st.rerun()

# ==============================
# 頁尾
# ==============================
st.divider()
st.caption("🦔 教師家長通知急救站｜Teacher SOS AI")
st.caption("AI 協助文字整理，重要資訊仍須由教師確認。")
