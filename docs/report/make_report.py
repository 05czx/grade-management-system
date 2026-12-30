# -*- coding: utf-8 -*-
"""两遍生成：先构建目录条目，再读取 LibreOffice 导出 PDF 的标题书签页码，回填静态目录。"""
import json
import os
import subprocess
import sys

from pypdf import PdfReader

PY = sys.executable
ROOT = r"C:\Users\lenovo\Desktop\javaweb课程设计"
REPORT_DIR = os.path.join(ROOT, "docs", "report")
BUILD = os.path.join(REPORT_DIR, "build_report.py")
DOCX = os.environ.get("REPORT_OUT") or os.path.join(ROOT, "提交材料", "大学成绩管理系统-设计报告.docx")
NODE = r"D:\DeepSeek\resources\runtime\primary-runtime\dependencies\node\bin\node.exe"
CLI = r"D:\DeepSeek\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai\libreoffice-kit\lib\cli.js"
HEADINGS_JSON = os.path.join(REPORT_DIR, "headings.json")
TOC_JSON = os.path.join(REPORT_DIR, "toc.json")
PDF_MID = os.path.join(REPORT_DIR, "report_mid.pdf")
PDF_FINAL = os.path.join(REPORT_DIR, "report_final.pdf")


def convert_pdf(pdf_path):
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    r = subprocess.run([NODE, CLI, "convert", "--input", DOCX, "--output", pdf_path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("convert failed:", r.stdout[-500:], r.stderr[-500:])
        raise SystemExit(1)


def outline_items(pdf_path):
    """读取 PDF 书签（由 Heading 样式导出），返回 [{level, title, page}]。"""
    reader = PdfReader(pdf_path)
    items = []

    def walk(outline, depth=0):
        for o in outline:
            if isinstance(o, list):
                walk(o, depth + 1)
            else:
                try:
                    pg = reader.get_destination_page_number(o) + 1
                except Exception:
                    pg = None
                items.append({"level": depth + 1, "title": o.title, "page": pg})

    walk(reader.outline)
    return items


def build(toc_data_path=None, headings_out=None):
    env = os.environ.copy()
    env.pop("TOC_DATA", None)
    env.pop("HEADINGS_OUT", None)
    if toc_data_path:
        env["TOC_DATA"] = toc_data_path
    if headings_out:
        env["HEADINGS_OUT"] = headings_out
    r = subprocess.run([PY, BUILD], env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("build failed:", r.stdout[-800:], r.stderr[-800:])
        raise SystemExit(1)
    print("build ok:", [ln for ln in r.stdout.splitlines()
                        if ln.startswith(("saved", "parsed", "headings"))])


# 第 1 遍：收集标题
build(headings_out=HEADINGS_JSON)
headings = json.load(open(HEADINGS_JSON, encoding="utf-8"))
print("headings:", len(headings))

# 第 2 遍：写入目录（页码暂为 0），建立与最终一致的版面
toc = [{"level": h["level"], "title": h["title"], "page": 0} for h in headings]
json.dump(toc, open(TOC_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
build(toc_data_path=TOC_JSON)
convert_pdf(PDF_MID)
items = outline_items(PDF_MID)
print("pdf outline entries:", len(items))
if len(items) != len(headings):
    print("outline/heading count mismatch")
    raise SystemExit(1)
mismatch = [(h["title"], it["title"]) for h, it in zip(headings, items) if h["title"] != it["title"]]
if mismatch:
    for a, b in mismatch[:5]:
        print("title mismatch:", a.encode("ascii", "backslashreplace").decode(), "|", b.encode("ascii", "backslashreplace").decode())
    raise SystemExit(1)
pages = [it["page"] for it in items]
if any(p is None for p in pages):
    print("some outline entries lack a page")
    raise SystemExit(1)

# 第 3 遍：回填真实页码
toc2 = [{"level": h["level"], "title": h["title"], "page": p} for h, p in zip(headings, pages)]
json.dump(toc2, open(TOC_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
build(toc_data_path=TOC_JSON)

# 校验最终版面与目录页码一致
convert_pdf(PDF_FINAL)
items2 = outline_items(PDF_FINAL)
pages2 = [it["page"] for it in items2]
bad = [(h["title"], p, q) for h, p, q in zip(headings, pages, pages2) if p != q]
print("final outline entries:", len(items2), "toc mismatches:", len(bad), "last page:", pages2[-1])
if len(items2) != len(headings) or bad:
    raise SystemExit(1)
print("DONE. TOC pages written for", len(toc2), "entries.")
