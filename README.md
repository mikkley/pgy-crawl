# pgy-crawl

A [Claude Code](https://claude.ai/code) Skill for batch-collecting XiaoHongShu PuGongYing (小红书蒲公英) KOL/blogger metrics into Excel spreadsheets.

## What it does

- Reads your Excel file with KOL entries (nickname, platform ID, profile link)
- Uses chrome-devtools MCP to navigate PGY platform in your own Chrome browser
- Calls PGY's signed APIs (`window._webmsxyw`) to fetch blogger data
- Writes metrics back to Excel: followers, read median, interaction rate, fan demographics, pricing, CPC, etc.
- Handles login detection, popup dismissal, rate limiting, and error recovery

## Installation

Copy the `pgy-crawl` folder to your Claude Code skills directory:

```bash
# Clone
git clone https://github.com/<your-username>/pgy-crawl.git

# Copy to Claude Code skills directory
cp -r pgy-crawl ~/.claude/skills/pgy-crawl
```

Or directly clone into the skills directory:

```bash
git clone https://github.com/<your-username>/pgy-crawl.git ~/.claude/skills/pgy-crawl
```

### Prerequisites

- [Claude Code](https://claude.ai/code) CLI
- [chrome-devtools MCP](https://github.com/anthropics/claude-code) server connected to your Chrome
- Python 3.10+ with `openpyxl`:
  ```bash
  pip3 install openpyxl
  ```

## Usage

In Claude Code, run:

```
/pgy-crawl
```

Then provide the path to your Excel file when prompted.

## How it works

1. **Phase 1 (Setup)**: Reads Excel headers, checks PGY login status, fetches sample API data from one KOL, and builds a column-to-API-field mapping for your confirmation.

2. **Phase 2 (Batch Crawl)**: Iterates through unfilled rows, navigates to each KOL's detail page, calls signed APIs, transforms the data, and writes it back to Excel.

3. **Phase 3 (Completion)**: Reports summary of crawled/skipped/failed entries.

## File Structure

```
pgy-crawl/
├── SKILL.md                    # Main skill instructions
├── scripts/
│   ├── read_excel.py           # Read Excel headers and unfilled rows
│   ├── write_excel.py          # Write data to specific Excel row
│   └── fetch_all_apis.js       # Browser-side signed API batch fetcher
└── references/
    └── api_fields.md           # PGY API response field reference
```

## Collected Metrics

| Metric | Source |
|--------|--------|
| 粉丝量 (followers) | blogger_info API |
| 阅读中位数 (read median) | notes_rate API (合作笔记, 90日, 自然流量) |
| 评论中位数 (comment median) | notes_rate API |
| 互动率 (interaction rate) | notes_rate API |
| 完播率/3s阅读率 | notes_rate API (daily + commercial) |
| 粉丝<18占比 | fans_profile API |
| 粉丝所在地前三省份 | fans_profile API |
| 裸价 (base price) | DOM extraction |
| CPC, 服务费, 总费用 | Calculated fields |

## License

MIT
