# 財務工程習題解析

把整學期的財務工程習題做成兩種成品：每章一支的解說影片，和一個放在 GitHub Pages 的互動教室網頁。

## 資料夾

| 路徑 | 內容 |
|---|---|
| `content/` | 所有內容的唯一來源。`chapters.yaml` 列章節，`ch02/` 這類資料夾放課程講解（`lecture.yaml`）和習題（`ex04.yaml`），`concepts/` 放可以點進去的概念頁 |
| `verify/` | 每題的驗算（sympy 逐步檢查，加蒙地卡羅對答案） |
| `tools/` | `check_content.py` 檢查連結和關鍵字，`build_web_data.py` 把 YAML 轉成網頁用的 JSON，`test_web.py` 用 Chrome 走一遍網頁並截圖 |
| `blender/` | 教室場景（`set_classroom.py`）、校色（`calibrate.py`）、算關鍵畫面（`render_keyframes.py`）、匯出給網頁用的 glb（`export_web.py`） |
| `web/` | 網頁本體，純靜態檔，可以直接放 GitHub Pages |
| `video/` | 影片版。`record_intro.py` 錄開場鏡頭（網頁場景自動走一遍），`record_solver.py` 錄解題面板自動播放（講解或單一習題，同時輸出每步的時間表），`make_chapter_video.py <章>` 一次組出整章（開場 + 講解 + 各題）。沒有配音就是無聲加字幕，有配音會自動接上 |

## 寫內容的規則

- 推導的每一步有 `from` 和 `to` 兩個公式。要讓兩邊的項能對應亮起來，把每一項包起來：原式用 `\fa{1}{…}`，新式用 `\fb{1}{…}`，再用 `terms` 寫哪一項對哪幾項，以及「為什麼」要連到哪個概念頁。
- 概念頁只有文字和公式，不配音、不做影片。每一頁都要有 `keywords`（至少一個中文、一個英文標準名稱），讓看不懂的人可以自己上網搜尋或問 AI。
- 每個概念只有一頁，別的地方用 id 連過去，不複製內容。往下點最後要走到國中數學。
- 簡報沒寫、我們補的說明，在步驟上標 `added: true`。

## 常用指令

```bash
python tools/check_content.py        # 改完內容先跑，連結、關鍵字、項對應有問題會列出來
python verify/ch02_ex04.py           # 驗算某一題
python tools/build_web_data.py       # 內容轉成 web/data/content.json
cd web && python -m http.server 8000 # 本機打開 http://localhost:8000
python tools/test_web.py             # 自動走一遍並截圖到 tools/shots/
```

教室模型要重新匯出時（需要 Blender 5.2）：

```bash
blender -b --factory-startup --python blender/export_web.py
```

## 注意

- 影片放進 repo 前先壓到每支 50MB 以下；GitHub 單檔上限 100MB，Pages 整站建議 1GB 以內。
- 簡報裡 Hull 教科書的圖不直接使用，要自己重畫或改寫。
