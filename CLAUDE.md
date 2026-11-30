# 商品貼文產生器（副業第一個作品）

## 使用者
- 程式新手：每一步都要說明「做什麼、為什麼」，需要使用者操作的地方要寫清楚點哪裡、輸入什麼指令。
- 每完成一步就停下來，等使用者確認再繼續。
- 全部用繁體中文、台灣用語溝通。

## 背景
使用者以前賣過水晶、養過鬥魚賣，每天拍照、想文案、發文太花時間，最後放棄。
這個工具要幫小賣家解決這個問題。長期目標是經營「小賣家的 AI 自動化」這個主題。

## 第一版規格
- Python + Streamlit 網頁介面
- AI：Google Gemini API（`google-genai` 套件，模型 `gemini-3.5-flash`，可看圖片）
  - 原規格是 `gemini-2.5-flash`，但它已不開放給新使用者（404）。`gemini-3.8-flash`、`3.7-flash` 在 2026-11-30 測試時忙線（503），所以先用 `3.5-flash`。
- 輸入：
  - 上傳一張商品照片
  - 類別：水晶 / 水族 / 手作 / 其他
  - 2～5 個關鍵字
  - 語氣：活潑 / 溫暖療癒 / 專業
- 輸出（一鍵產生），每段都能一鍵複製：
  1. IG 貼文（短句、emoji、10～15 個 hashtag）
  2. FB 貼文（完整介紹）
  3. 蝦皮商品描述（規格、特色、注意事項）
- 每個類別有專屬寫作提示（例：水晶寫能量與寓意，水族寫飼養條件）
- 產出文案全部用繁體中文、台灣用語

## 環境
- Windows，專案資料夾就是這個資料夾
- 虛擬環境 `.venv`，套件：streamlit、google-genai、python-dotenv
- API 金鑰放在 `.env`（`GEMINI_API_KEY=...`），**使用者自己貼金鑰，絕不要請使用者把金鑰貼在對話裡，也不要讀出或顯示金鑰內容**
- `.gitignore` 排除 `.env`、`.venv`

## 進度
1. [x] 建好環境，`test.py` 測試 Gemini 能否連上（Python 3.12.10，用 winget 安裝在使用者帳號下）
2. [x] Streamlit 網頁版（等使用者實測確認）
   - `app.py`：網頁介面；`generator.py`：提示詞與呼叫 Gemini（調文案主要改這裡的 `CATEGORY_GUIDES`、`TONE_GUIDES`、`build_prompt`）
   - 用 JSON 結構化輸出拿回 ig / fb / shopee 三段；忙線（503）時依 `MODELS` 清單自動換模型
   - 啟動：雙擊 `啟動.bat`，或 `.venv\Scripts\streamlit run app.py`
3. [ ] 使用者測試後一起調整文案品質（進行中）
   - 第 1 輪回饋（水晶）：要更專業、優點多一點、加神話傳說增加神祕感、分段清楚、不要有 AI 味
     → 已加：神話小故事、至少 4～5 個具體優點、FB 用 ✦ 小標題、蝦皮多【寓意與故事】、禁用 AI 套話清單、不替賣家承諾客製/免運
     → AI 改成回傳「段落 × 行」的清單，由程式負責換行（JSON 字串裡 AI 常漏掉換行）
   - 已知問題：AI 寫的神話細節會出錯（例如紫水晶傳說的少女名字、情節每次都不一樣）→ 考慮內建常見水晶的正確傳說資料
   - 免費額度：每個模型每天 20 次（含自動重試），429 時會自動換下一個模型，並在網頁開著期間跳過該模型
   - 改了 generator.py 之後要重啟 Streamlit 伺服器，網頁才會用新程式（Streamlit 不一定會重新載入被 import 的模組）
   - 改版（作品化）：工具名稱「拍立答」，風格「溫暖手作感」（米白 #FBF6EE、陶土 #A35F3B、深咖啡字 #4A3B2F，字體 Noto Sans TC + 霞鶩文楷 TC）
     - 類別改成下拉選單，共 14 類（generator.py 的 `CATEGORY_EXTRA` 決定順序與「第四區塊」名稱，`CATEGORY_GUIDES` 是各類寫作重點）；選「其他」可自行輸入類別
     - 頁面：主視覺 + 三步驟、左右兩張卡片、最下方「為什麼做拍立答」故事（使用者的親身經歷，文字可再由使用者修改）
     - 外觀設定在 `.streamlit/config.toml`，改了要重啟伺服器
   - 第 2 輪回饋：背景故事要依商品寫（歷史、文化、產地、工藝起源等），不一定是神話 → build_prompt 加了通用【背景故事】規則；水晶改「寓意與歷史」、手作改「背景與故事」
   - 使用者自備金鑰（BYOK）：網頁上方「🔑 你的 Gemini 金鑰」欄位，金鑰只存在該次網頁 session，不寫入任何檔案
     - 沒填時才用 .env 的金鑰（只有使用者自己電腦有）；放上網路時不要附 .env，訪客就必須用自己的金鑰
     - 額度依「金鑰雜湊 + 模型」分開記錄；金鑰無效會顯示中文提示
     - Gemini API 沒有簡單的「用 Google 帳號登入」方式，所以採用貼金鑰
   - 品牌故事：「我不會寫程式，這是 AI 幫我做出來的」（README 與網頁最下方），程式用 Claude Code、文案用 Gemini

## 部署
- GitHub（公開）：https://github.com/Todd19951210/pailida （帳號 Todd19951210，commit 用 noreply email）
- git 與 gh 已用 winget 安裝；PowerShell 裡若找不到 git，需重新整理 PATH 或重開 App
- 推送到 GitHub 屬於公開發布，每次 push 前要先問使用者
- 主機：Streamlit Community Cloud（主程式 app.py、Python 3.12，不設定 Secrets，訪客自備金鑰）
- 網址：https://7qmqd7brywub2pcms8cpbl.streamlit.app/ （2026-12-01 上線，使用者已在網路版測試成功；推到 GitHub main 會自動更新網站）
  - 想改好記的網址：share.streamlit.io → App 的 ⋮ → Settings → General → App URL，改了要同步更新 README
- 網路版觀察到可再調的地方：蝦皮【寓意與歷史】仍偏短、條列化，沒有講成故事；「對應頂輪」在特色和寓意重複出現

## 之後的方向（使用者已同意的順序）
1. 部署現有版本 → 2. 半自動發文（下載照片 + 複製文案 + 開 Meta Business Suite 排程、蝦皮批次上架 Excel）
→ 3. 串接 Meta API 自動發到使用者自己的 IG／粉專 → 4. 開放其他賣家（需 Meta 審查，先不做）
- 其他差異化點子：批次處理多張照片、記住店家設定、學習賣家過去貼文的風格
