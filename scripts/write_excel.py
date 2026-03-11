#!/usr/bin/env python3
"""Write a single row of data to Excel for pgy-crawl skill.

Usage:
  python3 write_excel.py <excel_path> --row 5 --data '{"粉丝量/w": 12.3, "中位数阅读": 5000}'
  python3 write_excel.py <excel_path> --row 5 --data '...' --output /path/to/output.xlsx
"""
import argparse
import json
import sys

import openpyxl


def _find_col(header_map, keyword):
    """Fuzzy match column name (case-insensitive substring)."""
    kw = keyword.lower().replace(' ', '').replace('\n', '')
    # Exact match first
    for header, idx in header_map.items():
        h = header.lower().replace(' ', '').replace('\n', '')
        if h == kw:
            return idx
    # Substring match
    for header, idx in header_map.items():
        h = header.lower().replace(' ', '').replace('\n', '')
        if kw in h or h in kw:
            return idx
    return None


def main():
    parser = argparse.ArgumentParser(description="Write row data to Excel")
    parser.add_argument("excel_path", help="Path to Excel file")
    parser.add_argument("--row", type=int, required=True, help="Row number (1-based)")
    parser.add_argument("--data", required=True, help="JSON object with column_name: value pairs")
    parser.add_argument("--output", default=None, help="Output path (default: overwrite input)")
    args = parser.parse_args()

    try:
        data = json.loads(args.data)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}))
        sys.exit(1)

    wb = openpyxl.load_workbook(args.excel_path)
    ws = wb.active

    # Build header map
    header_map = {}
    for col_idx, cell in enumerate(ws[1], 1):
        if cell.value:
            header_map[str(cell.value).replace('\n', '').strip()] = col_idx

    written = []
    skipped = []

    for col_name, value in data.items():
        col_idx = _find_col(header_map, col_name)
        if col_idx:
            ws.cell(row=args.row, column=col_idx, value=value)
            written.append(col_name)
        else:
            skipped.append(col_name)

    output_path = args.output or args.excel_path
    wb.save(output_path)

    print(json.dumps({
        "status": "ok",
        "row": args.row,
        "written": written,
        "skipped": skipped,
        "saved_to": output_path,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
