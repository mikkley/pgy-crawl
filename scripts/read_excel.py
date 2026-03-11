#!/usr/bin/env python3
"""Read Excel headers or unfilled rows for pgy-crawl skill.

Usage:
  python3 read_excel.py <excel_path> --mode headers
  python3 read_excel.py <excel_path> --mode rows [--skip-cols "col1,col2"]
"""
import argparse
import json
import re
import sys

import openpyxl


def extract_user_id(link):
    """Extract userId from XHS profile link."""
    if not link:
        return None
    m = re.search(r'/profile/([a-f0-9]{24})', str(link))
    return m.group(1) if m else None


def _find_col(header_map, keyword):
    """Fuzzy match column name."""
    kw = keyword.lower()
    for header, idx in header_map.items():
        if kw in header.lower():
            return idx
    return None


def read_headers(ws):
    """Return column info + first 2 sample rows."""
    headers = []
    for col_idx, cell in enumerate(ws[1], 1):
        if cell.value:
            name = str(cell.value).replace('\n', '').strip()
            samples = []
            for r in range(2, min(4, ws.max_row + 1)):
                v = ws.cell(row=r, column=col_idx).value
                samples.append(str(v) if v is not None else "")
            headers.append({"col": col_idx, "name": name, "samples": samples})
    return headers


def read_rows(ws, skip_cols_list):
    """Return rows where any skip_col is empty (needs crawling)."""
    # Build header map
    header_map = {}
    for col_idx, cell in enumerate(ws[1], 1):
        if cell.value:
            header_map[str(cell.value).replace('\n', '').strip()] = col_idx

    # Resolve skip columns
    skip_col_indices = []
    for sc in skip_cols_list:
        sc = sc.strip()
        if not sc:
            continue
        idx = _find_col(header_map, sc)
        if idx:
            skip_col_indices.append(idx)

    # Find key columns
    nickname_col = _find_col(header_map, '昵称')
    platform_id_col = _find_col(header_map, '平台id')
    link_col = _find_col(header_map, '链接')
    note_type_col = _find_col(header_map, '主要发布形式') or _find_col(header_map, '笔记类型')

    if not nickname_col:
        print(json.dumps({"error": "Missing required column: 昵称"}))
        sys.exit(1)

    rows = []
    for row_idx in range(2, ws.max_row + 1):
        nickname = ws.cell(row=row_idx, column=nickname_col).value
        if not nickname:
            continue

        # Check if any skip column is empty
        needs_crawl = False
        if skip_col_indices:
            for sci in skip_col_indices:
                val = ws.cell(row=row_idx, column=sci).value
                if val is None or str(val).strip() == '':
                    needs_crawl = True
                    break
        else:
            needs_crawl = True

        if not needs_crawl:
            continue

        platform_id = str(ws.cell(row=row_idx, column=platform_id_col).value or '').strip() if platform_id_col else ''
        link = ws.cell(row=row_idx, column=link_col).value if link_col else None
        note_type = ws.cell(row=row_idx, column=note_type_col).value if note_type_col else None
        user_id = extract_user_id(link)

        rows.append({
            "row": row_idx,
            "nickname": str(nickname).strip(),
            "platform_id": platform_id,
            "link": str(link) if link else "",
            "user_id": user_id,
            "note_type": str(note_type).strip() if note_type else None,
        })

    return rows


def main():
    parser = argparse.ArgumentParser(description="Read Excel for pgy-crawl")
    parser.add_argument("excel_path", help="Path to Excel file")
    parser.add_argument("--mode", required=True, choices=["headers", "rows"])
    parser.add_argument("--skip-cols", default="粉丝量,中位数阅读",
                        help="Comma-separated column keywords; rows where any is empty are returned")
    args = parser.parse_args()

    wb = openpyxl.load_workbook(args.excel_path, data_only=True)
    ws = wb.active

    if args.mode == "headers":
        result = read_headers(ws)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        skip_list = [s for s in args.skip_cols.split(",") if s.strip()]
        result = read_rows(ws, skip_list)
        print(json.dumps({"total": len(result), "rows": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
