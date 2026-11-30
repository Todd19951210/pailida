@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo 正在啟動商品貼文產生器，瀏覽器會自動打開...
echo 要關閉的話，直接關掉這個黑色視窗就好。
.venv\Scripts\streamlit.exe run app.py
pause
