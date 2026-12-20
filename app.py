
import streamlit as st
from google import genai

# =====================================
# 1. 網頁基本設定
# =====================================

st.set_page_config(
    page_title="教師家長通知急救站",
    page_icon="🦔",
    layout="centered"
)

# =====================================
# 2. 網頁視覺設計
# =====================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans TC', sans-serif;
}

.stApp {
    background: #FAF8F2;
}

.main .block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(135deg, #E8F0E8, #F8EACB);
    padding: 30px 24px;
    border-radius: 22px;
    text-align: center;
    margin-bottom: 22px;
}

.hero h1 {
    color: #486653;
    font-size: 30px;
    font-weight: 700;
}

.hero p {
    color: #667565;
    font-size: 15px;
}

.feature {
    background: white;
    border: 1px solid #E6E6DB;
    border-radius: 15px;
    padding: 15px;
    margin: 5px 0;
}

.stButton > button {
    border-radius: 12px;
    min-height: 45px;
    font-weight: 600;
}

.result-title {
    color: #486653;
    font-weight: 700;
    font-size: 20px;
}

.footer {
    text-align: center;
    color: #999;
    font-size: 12px;
    padding: 25px 0;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# 3. AI 系統角色
# =====================================

SYSTEM_PROMPT = """
你是「教師家長通知急救站」的 AI 親師溝通助理。

你的服務對象是臺灣國小教師。
你熟悉國小教育現場、班級經營及親師溝通。

【文字原則】
1. 一律使用臺灣繁體中文。
2. 語氣自然、溫暖、有禮貌。
3. 保留教師提供的原始意思。
4. 不得自行編造日期、時間、地點、
   人物、事件原因及處理結果。
5. 資訊不足時，以【請補充】標示。
6. 學生事件必須客觀、中立，
   不責怪學生、家長或其他人。
7. 不得擅自加入教師未提供的承諾。
8. 不要使用過度官腔或冗長的語句。
9. 輸出應能直接複製使用。
10. 不要在文字前面加入不必要的分析。

【隱私原則】
不要要求使用者提供學生完整姓名、
身分證字號、住址或其他敏感個資。
若輸入含有明顯個資，提醒使用者匿名化。
"""

# =====================================
# 4. 四大功能指令
# =====================================

TASKS = {
    "📢 通知急救": """
請將教師提供的資料整理成完整的家長通知。

要求：
- 適合 LINE 家長群組。
- 有適當稱呼及開頭。
- 清楚整理日期、時間、地點及注意事項。
- 條列重要資訊。
- 結尾自然且有禮貌。
- 缺少資料時標記【請補充】。
""",

    "📝 事件回報": """
請將教師提供的學生事件整理成家長回報訊息。

依照以下順序：
1. 事件發生經過
2. 教師得知及處理情形
3. 後續觀察
4. 必要的家長提醒

要求：
- 客觀、中立。
- 不推測未提供的原因。
- 不責怪任何學生。
- 不誇大事件嚴重程度。
- 適合私訊家長。
""",

    "💬 語氣轉換": """
請協助教師潤飾原始文字。

保留原意及所有重要資訊，
改善語句流暢度、禮貌程度及可讀性。

不得擅自增加新的事實。
""",

    "🦔 老師碎念翻譯機": """
請將教師日常口語、提醒或碎念，
轉換成適合與家長溝通的文字。

要求：
- 保留原本提醒的重點。
- 不要讓家長感到被責備。
- 表達清楚、自然、有禮貌。
- 可以適度幽默，但不要失去專業。
"""
}

# =====================================
# 5. 網頁首頁
# =====================================

st.markdown("""
<div class="hero">
    <div style="font-size:55px;">🦔</div>
    <h1>教師家長通知急救站</h1>
    <p>Teacher SOS AI</p>
    <p>老師負責教學，通知交給 AI！</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
### 👋 老師，今天又有通知要寫嗎？

別擔心！把腦袋裡的重點交給我，
讓 AI 幫你整理成家長看得懂的文字。
""")

# =====================================
# 6. 功能選擇
# =====================================

st.markdown("### 🧰 選擇你的急救功能")

task = st.radio(
    "請選擇功能",
    list(TASKS.keys()),
    horizontal=False,
    label_visibility="collapsed"
)

st.divider()

# =====================================
# 7. 使用者輸入
# =====================================

st.markdown(f"### {task}")

if task == "📢 通知急救":
    placeholder = """例如：
下週五舉辦校外教學，
早上8點出發，
穿著運動服及運動鞋，
攜帶水壺、健保卡及帽子。"""

elif task == "📝 事件回報":
    placeholder = """例如：
學生下課時在遊樂器材附近跌倒，
老師得知後帶學生至健康中心，
由護理師協助處理，
後續持續觀察。"""

elif task == "💬 語氣轉換":
    placeholder = """請貼上想要修改的原始文字。"""

else:
    placeholder = """例如：
明天要考試了，
拜託不要再忘記帶課本和文具！"""

user_input = st.text_area(
    "請輸入事件重點或原始文字",
    placeholder=placeholder,
    height=180
)

tone = st.selectbox(
    "🎨 選擇文字語氣",
    ["親切自然", "正式專業", "委婉溫和"]
)

if task == "💬 語氣轉換":
    st.caption("你可以貼上原始訊息，AI 將依照指定語氣重新潤飾。")

st.info(
    "🔒 隱私提醒：請勿輸入學生完整姓名、"
    "身分證字號、住址或其他敏感個資。"
)

# =====================================
# 8. Gemini AI 生成
# =====================================

if st.button("✨ 啟動 AI 急救！", type="primary", use_container_width=True):

    if not user_input.strip():
        st.warning("老師，請先輸入一些內容喔！")
        st.stop()

    if len(user_input) > 5000:
        st.warning("輸入內容過長，請精簡至 5,000 字以內。")
        st.stop()

    if "@" in user_input and ".com" in user_input.lower():
        st.warning("請確認內容是否含有個人聯絡資訊，建議先匿名化。")

    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        st.error(
            "尚未設定 Gemini API Key。"
            "請至 Streamlit App Settings → Secrets 設定。"
        )
        st.stop()

    prompt = f"""
{SYSTEM_PROMPT}

【目前工作模式】
{TASKS[task]}

【指定語氣】
{tone}

【教師輸入內容】
{user_input}

請依照以上規則產生完整文字。
"""

    try:
        with st.spinner("🦔 刺蝟老師正在幫你整理文字……"):

            client = genai.Client(api_key=api_key)

            response = client.interactions.create(
                model="gemini-3.8-flash",
                input=prompt
            )

            result = response.output_text

            if not result:
                st.error("AI 沒有產生文字，請再試一次。")
                st.stop()

            st.session_state["generated_result"] = result

        st.success("急救完成！老師辛苦了！")

    except Exception as e:
        st.error("生成失敗，請檢查 API 設定或稍後再試。")
        st.caption(f"錯誤資訊：{str(e)[:500]}")

# =====================================
# 9. 顯示生成結果
# =====================================

if st.session_state.get("generated_result"):

    st.divider()

    st.markdown(
        '<div class="result-title">🎉 AI 急救成果</div>',
        unsafe_allow_html=True
    )

    st.code(
        st.session_state["generated_result"],
        language=None
    )

    st.caption(
        "請先檢查日期、時間及事件內容是否正確，"
        "確認後再複製傳送給家長。"
    )

    if st.button("🗑️ 清除生成結果"):
        del st.session_state["generated_result"]
        st.rerun()

# =====================================
# 10. 頁尾
# =====================================

st.markdown("""
<div class="footer">
    🦔 Teacher SOS AI<br>
    教師家長通知急救站<br>
    讓親師溝通更輕鬆，讓教學時間更完整。
</div>
""", unsafe_allow_html=True)
