"""拍立答：網頁介面。啟動方式：雙擊「啟動.bat」，或 .venv/Scripts/streamlit run app.py"""
import re

import streamlit as st

from generator import CATEGORIES, TONES, default_api_key, generate_posts

# 意見回饋表單（Google 表單）網址；留空就不顯示回饋按鈕
FEEDBACK_URL = "https://forms.gle/XeEDooCSGoNR9pj4A"

st.set_page_config(page_title="拍立答｜小賣家的文案助手", page_icon="📷", layout="wide")

# ---------- 外觀（溫暖手作感） ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=LXGW+WenKai+TC:wght@400;700&display=swap');

html, body, [data-testid="stAppViewContainer"], button, input, textarea {
    font-family: 'Noto Sans TC', sans-serif;
}
[data-testid="stMainBlockContainer"] { max-width: 1180px; padding-top: 2rem; }

/* 主視覺 */
.hero {
    text-align: center;
    padding: 2.6rem 1.2rem 2rem;
    margin-bottom: 1.6rem;
    border-radius: 28px;
    border: 1.5px dashed #D8BFA0;
    background:
        radial-gradient(circle at 12% 20%, #F6E3CC 0, transparent 38%),
        radial-gradient(circle at 88% 80%, #EFDCCB 0, transparent 40%),
        #FFFBF5;
}
.hero .brand {
    font-family: 'LXGW WenKai TC', serif;
    font-size: clamp(2.6rem, 7vw, 3.8rem);
    font-weight: 700;
    color: #7A4428;
    letter-spacing: .12em;
    line-height: 1.1;
}
.hero .tagline {
    font-family: 'LXGW WenKai TC', serif;
    font-size: clamp(1.15rem, 3vw, 1.5rem);
    color: #5B4636;
    margin-top: .6rem;
}
.hero .sub { color: #8A7462; margin-top: .4rem; font-size: .98rem; }
.steps { display: flex; gap: .6rem; justify-content: center; flex-wrap: wrap; margin-top: 1.3rem; }
.steps span {
    background: #F3E8D8; color: #6B4A33;
    padding: .38rem .95rem; border-radius: 999px; font-size: .92rem;
}

/* 卡片 */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {
    background: #FFFDF9;
    border-color: #EADBC6 !important;
    box-shadow: 0 6px 22px rgba(122, 68, 40, .07);
}
.card-title {
    font-family: 'LXGW WenKai TC', serif;
    font-size: 1.35rem; font-weight: 700; color: #7A4428; margin-bottom: .2rem;
}
.empty { text-align: center; color: #8A7462; padding: 3.2rem 1rem; line-height: 1.9; }
.empty .big { font-size: 3rem; }

/* 關於這個作品 */
.about {
    margin-top: 2.2rem; padding: 1.6rem 1.8rem;
    border-radius: 22px; background: #F3E8D8; color: #5B4636; line-height: 1.9;
}
.about h3 { font-family: 'LXGW WenKai TC', serif; color: #7A4428; margin: 0 0 .4rem; }
.foot { text-align: center; color: #A08B78; font-size: .85rem; margin: 1.4rem 0 .6rem; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------- 主視覺 ----------
st.markdown(
    """
<div class="hero">
  <div class="brand">拍立答</div>
  <div class="tagline">拍一張照，IG・FB・蝦皮文案一次寫好</div>
  <div class="sub">專為小賣家設計，把想文案的時間，留給商品和客人。</div>
  <div class="steps">
    <span>① 上傳商品照片</span><span>② 選類別與語氣</span><span>③ 一鍵複製貼上</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

left, right = st.columns([1, 1.35], gap="large")

# ---------- 左邊：輸入 ----------
with left, st.container(border=True):
    # ----- 金鑰：每個人用自己的 Gemini 金鑰，額度各自計算 -----
    env_key = default_api_key()
    with st.expander("🔑 你的 Gemini 金鑰", expanded=not env_key):
        user_key = st.text_input(
            "Gemini API 金鑰",
            type="password",
            placeholder="AIza 開頭的一串文字",
            help="金鑰只暫存在這次開啟的網頁中，關閉或重新整理後就會清除，不會被儲存。",
        ).strip()
        st.markdown(
            "還沒有金鑰？免費申請，約 1 分鐘：\n"
            "1. 到 [Google AI Studio](https://aistudio.google.com/apikey) 用 Google 帳號登入\n"
            "2. 點「Create API key」建立金鑰\n"
            "3. 複製金鑰，貼到上面的欄位"
        )
        if env_key and not user_key:
            st.caption("目前使用這台電腦設定的金鑰（.env）。")
    api_key = user_key or env_key

    st.markdown('<div class="card-title">📷 商品資料</div>', unsafe_allow_html=True)

    photo = st.file_uploader("商品照片", type=["jpg", "jpeg", "png", "webp"])
    if photo:
        st.image(photo, width="stretch")

    category = st.selectbox("商品類別", CATEGORIES, index=None, placeholder="請選擇商品類別")
    if category == "其他":
        custom = st.text_input("你的商品類別是？", placeholder="例如：香氛蠟燭、文具、露營用品")
        category = custom.strip() or "其他"

    keywords_text = st.text_input(
        "關鍵字（2～5 個，用空格或逗號分開）",
        placeholder="例如：紫水晶 手鍊 招人緣 送禮",
    )
    keywords = [k for k in re.split(r"[\s,，、]+", keywords_text) if k]

    tone = st.segmented_control("語氣", TONES, default="溫暖療癒")

    clicked = st.button("✨ 產生文案", type="primary", width="stretch")

# ---------- 按下按鈕：檢查輸入、呼叫 AI ----------
if clicked:
    problems = []
    if not api_key:
        problems.append("請先在最上面輸入你的 Gemini 金鑰。")
    if not photo:
        problems.append("請先上傳一張商品照片。")
    if not category:
        problems.append("請選擇商品類別。")
    if not 2 <= len(keywords) <= 5:
        problems.append(f"關鍵字要 2～5 個，目前是 {len(keywords)} 個。")
    if not tone:
        problems.append("請選擇語氣。")
    if problems:
        for p in problems:
            left.warning(p)
    else:
        with right, st.spinner("正在看照片、寫文案，大約需要 10～30 秒⋯"):
            try:
                st.session_state.posts = generate_posts(
                    photo.getvalue(), category, keywords, tone, api_key
                )
            except Exception as e:
                st.session_state.pop("posts", None)
                right.error(f"產生失敗：{e}")

# ---------- 右邊：輸出 ----------
with right, st.container(border=True):
    st.markdown('<div class="card-title">✍️ 你的文案</div>', unsafe_allow_html=True)
    posts = st.session_state.get("posts")
    if posts:
        st.caption("每段右上角的 📋 按鈕可以一鍵複製。")
        tab_ig, tab_fb, tab_shopee = st.tabs(["IG 貼文", "FB 貼文", "蝦皮商品描述"])
        for tab, text in [(tab_ig, posts.ig), (tab_fb, posts.fb), (tab_shopee, posts.shopee)]:
            with tab:
                st.code(text, language=None, wrap_lines=True)
        if FEEDBACK_URL:
            st.markdown("**文案你敢直接用嗎？花 1 分鐘告訴我，我會照著改 🙏**")
            st.link_button("💬 給拍立答意見回饋", FEEDBACK_URL, width="stretch")
    else:
        st.markdown(
            """
<div class="empty">
  <div class="big">🧺</div>
  填好左邊的商品資料，按下「產生文案」<br>
  IG、FB、蝦皮三種文案會出現在這裡
</div>
""",
            unsafe_allow_html=True,
        )

# ---------- 關於這個作品 ----------
if FEEDBACK_URL:
    st.markdown(
        f'<div class="foot" style="font-size:.95rem;margin-top:2rem">'
        f'有任何想法或想要的功能？<a href="{FEEDBACK_URL}" target="_blank">歡迎留言給我</a></div>',
        unsafe_allow_html=True,
    )
st.markdown(
    """
<div class="about">
  <h3>為什麼做拍立答</h3>
  我以前在網路上賣水晶，也養過鬥魚來賣。每天拍照、想文案、發文要花好幾個小時，最後撐不下去，只好放棄。<br>
  後來我想：如果拍完照，文案就能自動寫好呢？拍立答就是這樣來的。希望讓每個小賣家，都能把時間留給商品和客人。
  <h3 style="margin-top:1.2rem">我不會寫程式，這是 AI 幫我做出來的</h3>
  我完全不會寫程式。這個工具的每一行程式碼都是 AI 寫的：我負責說清楚想要什麼、拿真實商品照片測試、告訴 AI 哪裡要改，從第一版到上線，全靠這樣一來一往完成。<br>
  寫程式用 Claude Code，寫文案用 Google Gemini。<b>如果我做得到，你也做得到。</b>
</div>
<div class="foot">拍立答・小賣家的 AI 自動化・文案由 Google Gemini 產生，發布前請再看過一次</div>
""",
    unsafe_allow_html=True,
)
