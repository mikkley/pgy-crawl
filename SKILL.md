---
name: pgy-crawl
description: Crawl XiaoHongShu (小红书) PuGongYing (蒲公英) KOL data into Excel spreadsheets using chrome-devtools MCP. Use when the user needs to batch-collect blogger metrics (followers, read median, interaction rate, fan demographics, pricing) from PGY platform and fill them into an Excel file. Triggers include requests like "爬取蒲公英达人数据", "抓取KOL数据到Excel", "蒲公英数据采集", or running /pgy-crawl command.
---

# PGY KOL Data Crawler

Batch-collect XiaoHongShu PuGongYing (蒲公英) blogger metrics into Excel via chrome-devtools MCP + signed API calls.

## Prerequisites

- **chrome-devtools MCP** connected to user's Chrome (PGY must be open)
- **openpyxl** installed: `pip3 install openpyxl`
- Excel file with columns: 昵称, 平台id, 链接 (at minimum)

## Workflow

### Phase 1: Setup & Field Mapping (interactive, once per Excel)

1. Read Excel headers:
   ```
   Bash: python3 {SKILL_DIR}/scripts/read_excel.py "<excel_path>" --mode headers
   ```
2. Navigate to PGY and check login:
   ```
   navigate_page → https://pgy.xiaohongshu.com/solar/pre-trade/note/kol
   take_snapshot → look for "发起合作"
   ```
3. If not logged in → tell user to log in manually → `wait_for ["发起合作"]`
4. Get unfilled rows:
   ```
   Bash: python3 {SKILL_DIR}/scripts/read_excel.py "<excel_path>" --mode rows --skip-cols "粉丝量,中位数阅读"
   ```
5. Take first KOL with a userId → navigate to detail page:
   ```
   navigate_page → https://pgy.xiaohongshu.com/solar/pre-trade/blogger-detail/{userId}
   wait_for ["合作报价"]
   ```
6. Read `{SKILL_DIR}/scripts/fetch_all_apis.js`, then run it via `evaluate_script`:
   ```
   evaluate_script: function from fetch_all_apis.js, args: [userId, noteTypeParam]
   ```
7. Compare Excel column names ↔ API response fields. Read `{SKILL_DIR}/references/api_fields.md` for field mapping reference. Build a mapping dict like:
   ```
   {
     "粉丝量/w": "blogger_info.fansCount / 10000",
     "中位数阅读（合作形式90天商业笔记自然流量）": "notes_rate_coop.readMedian",
     "中位评论量（商业笔记90天）": "notes_rate_coop.commentMedian",
     "互动率（商单）": "notes_rate_coop.interactionRate / 100",
     "视频日常完播率/日常笔记3s阅读率": "notes_rate_daily.videoFullViewRate / 100 OR picture3sViewRate / 100",
     "商单视频笔记完播率/商单图文笔记3s阅读率": "notes_rate_coop.videoFullViewRate / 100 OR picture3sViewRate / 100",
     "粉丝＜18占比": "fans_profile.ages[group='<18'].percent",
     "粉丝所在地前三省份": "fans_profile.provinces[:3].name joined by 、(exclude 海外/港澳台)",
     "裸价": "price_data.imagePrice OR videoPrice (based on note type)",
     "CPC": "裸价 / 阅读中位数",
     "服务费": "裸价 × 0.10",
     "总费用": "裸价 + 服务费"
   }
   ```
8. `AskUserQuestion` to confirm mapping with user.

### Phase 2: Batch Crawl (automated, per KOL row)

For each unfilled row:

1. **Rate limit**: sleep 8–15 seconds (random)
2. **Resolve userId**: extract from link column (`/profile/([a-f0-9]{24})`) — already done by read_excel.py
3. **Navigate**:
   ```
   navigate_page → https://pgy.xiaohongshu.com/solar/pre-trade/blogger-detail/{userId}
   wait_for ["合作报价"]   (timeout 15s)
   ```
4. **Dismiss popups**: `take_snapshot` → scan for modal/dialog → `click` close button or `press_key Escape`
5. **Fetch data**: `evaluate_script` with `fetch_all_apis.js` args `[userId, noteTypeParam]`
   - noteTypeParam: "1"=图文, "2"=视频, "3"=全部. Derive from Excel's 主要发布形式 column.
6. **Transform data** per mapping:
   - `fansCount / 10000` → round 1 decimal
   - `interactionRate / 100` → round 3 decimals
   - `videoFullViewRate / 100` or `picture3sViewRate / 100` → round 3 decimals
   - Filter provinces: exclude 海外/中国/台湾/香港/澳门, take top 3, join with 、
   - Calculate: CPC = 裸价 / readMedian, 服务费 = 裸价 × 0.10, 总费用 = 裸价 + 服务费
7. **Write to Excel**:
   ```
   Bash: python3 {SKILL_DIR}/scripts/write_excel.py "<excel_path>" --row {row} --data '<json>'
   ```
8. **Report progress**: "已完成 {n}/{total}: {nickname}"

### Phase 3: Completion

- Report summary: total crawled, skipped, failed
- Note any KOLs that failed repeatedly for manual review

## Error Handling

| Error | Detection | Action |
|-------|-----------|--------|
| Not logged in / 401 | `take_snapshot` shows login page; API returns `http_401` | Stop crawl, ask user to re-login, `wait_for ["发起合作"]` |
| Sign unavailable | `fetch_all_apis.js` returns `__error: sign_not_available` | Re-navigate to detail page, retry up to 2× |
| API empty/error | Response has `__error` or missing expected fields | Retry up to 3× with increasing delay (3s, 6s, 12s) |
| Popup blocking | `take_snapshot` shows modal overlay | `click` close button; fallback `press_key Escape` |
| Excel locked | write_excel.py returns error | Ask user to close Excel, retry |
| Rate limited | HTTP 429 or repeated failures | Pause 60s, then resume |

## Popup Detection

After each `navigate_page`, run `take_snapshot`. Look for:
- Elements with text containing "关闭", "×", "我知道了", "确定" inside modal/dialog containers
- Click the close element; if not found, try `press_key Escape`

## Key Notes

- **noteType mapping**: Excel 主要发布形式 → "图文"→"1", "视频"→"2", default→"3"
- **Province filtering**: Always exclude: 海外, 中国, 台湾, 香港, 澳门
- **Percentage fields**: API returns raw percentage numbers (e.g., "3.5" = 3.5%), divide by 100 for Excel decimal format
- **Resume support**: read_excel.py `--skip-cols` automatically skips rows that already have data
