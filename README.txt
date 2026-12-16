飛車雷達 V2.0｜中國大陸 QQ飛車手遊非官方助手

【重要】此包是前端 + 可部署的自動更新服務，還未部署成公開網站。
不需要使用 V1，不需要 QQ 密碼，不需要 API 金鑰。不支援端遊、台服、國際服。

部署方式（GitHub Pages，免費公開 repository 方案）
1. 到 https://github.com/new 建立一個 Public repository，例如 qq-speed-radar，預設分支 main。
2. 將 ZIP 解壓縮，保留所有路徑（尤其 .github/workflows/radar.yml）。
   最簡單是用電腦 Git 或 GitHub Desktop 將整個解壓後的目錄內容提交到 main。
   若只有 iPhone，可用 Safari 的桌面版 GitHub 網頁逐檔建立／上傳，
   .github/workflows/radar.yml 必須用正確完整路徑建立，不可只上傳 ZIP。
3. Repository Settings → Pages → Build and deployment → Source 選 GitHub Actions。
   若 Actions 欄沒有工作流程，檢查 .github/workflows/radar.yml 是否在 main 的正確路徑。
4. Actions → 飛車雷達自動更新與發布 → Run workflow → main → Run workflow。
   如果第一次推送時尚未選 Pages Source，完成設定後再手動執行一次即可。
5. Actions 的 deploy 工作成功後，Settings → Pages 會顯示真正的網站網址。
   Safari 開啟它 → 分享 → 加入主畫面。
6. 更新頻率：每六小時（UTC 00:17、06:17、12:17、18:17；台灣時間 08:17、14:17、20:17、02:17）。
   GitHub 排程可能延遲，公開 repository 60 天無活動可能停用排程，可於 Actions 重新啟用。
   手機開啟網頁、回到前景或每10分鐘在前景時，會重新讀取已發布的資料。

【目錄】
site/：網站（可單獨使用 Netlify Drop，但如此只有快照，沒有自動更新）
scripts/update.py：定時來源抓取、平台過濾、去重、更新狀態
scripts/test_update.py：離線測試
.github/workflows/radar.yml：定時抓取、保存與 GitHub Pages 發布工作流程
requirements.txt：Python 依賴

【資訊來源與限制】
1. 公開手遊活動檔案：逐筆檢查原始連結及平台；排除 speed.qq.com、端遊及台服字樣。
   只有日期明確的獨立活動或能保守拆分的每週活動可自動進入日曆。
2. 佛系明珠：Bing RSS 搜尋公開新浪貼文，再核對原頁作者與手遊標籤；只進爆料欄，不自動當正式返場。
3. 手遊官方：Bing RSS 搜尋騰訊新聞及官方網站，再核對手遊平台及官方作者。
   搜尋索引可能滯後；登入限制、純圖片公告、網站改版、反爬或 RSS 不可用時可能漏收。
4. 不會把未知保底、抽獎費用或未確認日期自動填上。不會把只知道發布日的新聞當作活動開始日。
5. 失敗保留之前資料並在「我的」顯示各來源狀態。活動資料日期只在新增活動時推進。
6. 不是官方即時 API，也不保證涵蓋所有當期尋寶；不要依照未核實資料儲值。
7. 願望清單、個人計算存本機；沒有跨裝置同步或背景推播。

【驗證】
在本地執行 Python 4 項單元測試及 JavaScript 語法檢查。實際網路抓取和 GitHub Pages 上線尚未驗證，因本製作環境無法對外連線及無你的 GitHub repository 權限。
