# -*- coding: utf-8 -*-
"""按学校模板生成《大学成绩管理系统》Java Web 课程设计报告（Word 文档）。

模板要求：
- 封面：江西理工大学工业软件学院 / 《Java Web应用》课程设计报告 / 学年学期 / 信息表
- 目录采用小四号黑体
- 标题（一 二 三 …）：黑体四号；小标题（1.1 …）：黑体小四；正文：宋体小四号，行距 20 磅
- 章节结构：一 引言 … 七 总结与展望 + 附录
"""
import json
import os
import re

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = r"C:\Users\lenovo\Desktop\javaweb课程设计"
SHOTS = os.path.join(ROOT, "docs", "screenshots")
OUT = os.environ.get("REPORT_OUT") or os.path.join(ROOT, "提交材料", "大学成绩管理系统-设计报告.docx")
SCHEMA = os.path.join(ROOT, "sql", "01_schema.sql")

TOC_DATA = None
if os.environ.get("TOC_DATA") and os.path.exists(os.environ["TOC_DATA"]):
    with open(os.environ["TOC_DATA"], encoding="utf-8") as f:
        TOC_DATA = json.load(f)
HEADINGS = []

CN_BODY = "宋体"
CN_HEAD = "黑体"
COVER_FONT = "华文中宋"
EN = "Times New Roman"
MONO = "Consolas"
CONTENT_W = 14.2  # cm，正文可用宽度约 14.65cm

doc = Document()

# ----------------------------- 页面设置（与模板一致） -----------------------------
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(3.175)
sec.right_margin = Cm(3.175)
sec.header_distance = Cm(1.5)
sec.footer_distance = Cm(1.5)


def set_run_font(run, cn=CN_BODY, en=EN, size=12, bold=None, italic=None, color=None):
    run.font.name = en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_style_font(style, cn, en, size, bold=None, color=None):
    style.font.name = en
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color is not None:
        style.font.color.rgb = RGBColor(*color)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)


# 正文样式：宋体小四、行距 20 磅
normal = doc.styles["Normal"]
set_style_font(normal, CN_BODY, EN, 12)
normal.paragraph_format.line_spacing = Pt(20)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# 标题样式：一级黑体四号、二级/三级黑体小四（同时保留大纲级别用于目录）
HEADING_SPEC = {1: (14, 12, 4), 2: (12, 8, 2), 3: (12, 6, 0)}
for lvl, (sz, before, after) in HEADING_SPEC.items():
    st = doc.styles[f"Heading {lvl}"]
    set_style_font(st, CN_HEAD, CN_HEAD, sz, bold=True, color=(0, 0, 0))
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    st.paragraph_format.page_break_before = False


# ----------------------------- 段落 / 表格 / 图片辅助 -----------------------------
def para(text="", indent=True, bold=False, size=12, align="justify", cn=CN_BODY, en=EN,
         before=0, after=0, line=20, color=None, italic=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = Pt(line)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "left":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if text:
        r = p.add_run(text)
        set_run_font(r, cn=cn, en=en, size=size, bold=bold, italic=italic, color=color)
    return p


def bullet(text, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.74)
    pf.first_line_indent = Cm(-0.37)
    pf.line_spacing = Pt(20)
    pf.space_after = Pt(0)
    r = p.add_run("● " + text)
    set_run_font(r, size=size)
    return p


def h1(text):
    p = doc.add_paragraph(style="Heading 1")
    r = p.add_run(text)
    set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=14, bold=True, color=(0, 0, 0))
    HEADINGS.append({"level": 1, "title": text})


def h2(text):
    p = doc.add_paragraph(style="Heading 2")
    r = p.add_run(text)
    set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=12, bold=True, color=(0, 0, 0))
    HEADINGS.append({"level": 2, "title": text})


def h2_large(text):
    """附录 1/2/3：大纲级别为二级，但版式为黑体四号（与模板一致）。"""
    p = doc.add_paragraph(style="Heading 2")
    r = p.add_run(text)
    set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=14, bold=True, color=(0, 0, 0))
    HEADINGS.append({"level": 2, "title": text})


def h3(text):
    p = doc.add_paragraph(style="Heading 3")
    r = p.add_run(text)
    set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=12, bold=True, color=(0, 0, 0))
    HEADINGS.append({"level": 3, "title": text})


def sub_title(text):
    """表结构小节标题：黑体小四加粗，不进入目录。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(2)
    pf.line_spacing = Pt(20)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=12, bold=True, color=(0, 0, 0))


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def caption(text):
    p = para(text, indent=False, bold=True, size=10.5, align="center", before=4, after=3, line=16)
    p.paragraph_format.keep_with_next = True
    return p


def add_table(headers, rows, widths=None, font_size=9, header_fill="D9E2F3", center_cols=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    center_cols = set(center_cols or [])
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        set_run_font(r, size=font_size, bold=True)
        shade_cell(hdr[i], header_fill)
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.first_line_indent = Pt(0)
            if i in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run_font(r, size=font_size)
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if widths:
        total = sum(widths)
        scale = min(1.0, CONTENT_W / total)
        for i, w in enumerate(widths):
            ww = w * scale
            table.columns[i].width = Cm(ww)
            for cell in table.columns[i].cells:
                cell.width = Cm(ww)
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    return table


def add_image(filename, cap, width=13.8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(SHOTS, filename), width=Cm(width))
    caption(cap)


def code_block(code, size=8.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.35)
    pf.space_before = Pt(3)
    pf.space_after = Pt(5)
    pf.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    shade_paragraph(p, "F2F2F2")
    lines = code.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        r = p.add_run(line)
        set_run_font(r, cn=CN_BODY, en=MONO, size=size)
        if idx < len(lines) - 1:
            r.add_break()


def _field_run(p, kind, instr=None, size=10.5):
    r = p.add_run()
    set_run_font(r, size=size)
    if kind == "instr":
        el = OxmlElement("w:instrText")
        el.set(qn("xml:space"), "preserve")
        el.text = instr
    else:
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
    r._r.append(el)
    return r


def render_toc():
    """目录：域 + 缓存条目（黑体小四），Word 打开时可按域自动更新。"""
    if not TOC_DATA:
        para("（目录生成中……）", indent=False, size=12, color=(0x60, 0x60, 0x60))
        return
    entry_paras = []
    for item in TOC_DATA:
        lvl = int(item["level"])
        title = item["title"]
        pg = item.get("page", "")
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.3
        pf.space_before = Pt(4 if lvl == 1 else 0)
        pf.space_after = Pt(1)
        pf.tab_stops.add_tab_stop(Cm(14.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = p.add_run(title)
        set_run_font(r, cn=CN_HEAD, en=CN_HEAD, size=12, bold=True, color=(0, 0, 0))
        r2 = p.add_run("\t" + str(pg))
        set_run_font(r2, cn=CN_BODY, en=EN, size=12)
        entry_paras.append(p)
    if not entry_paras:
        return
    first, last = entry_paras[0], entry_paras[-1]
    for idx, (kind, instr) in enumerate([
        ("begin", None),
        ("instr", ' TOC \\o "1-3" \\h \\z \\u '),
        ("separate", None),
    ]):
        r = _field_run(first, kind, instr, size=10.5)
        first._p.remove(r._r)
        first._p.insert(1 + idx, r._r)
    _field_run(last, "end", size=10.5)


# 页脚页码（封面不显示）；不设页眉（与模板一致）
sec.different_first_page_header_footer = True
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = fp.add_run("第 ")
set_run_font(r1, size=9)
r = fp.add_run()
set_run_font(r, size=9)
fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r._r.append(fc)
r = fp.add_run()
set_run_font(r, size=9)
it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " PAGE "; r._r.append(it)
r = fp.add_run()
set_run_font(r, size=9)
fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); r._r.append(fc)
r = fp.add_run("1")
set_run_font(r, size=9)
r = fp.add_run()
set_run_font(r, size=9)
fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); r._r.append(fc)
r2 = fp.add_run(" 页")
set_run_font(r2, size=9)

# 打开 Word 时更新域
settings = doc.settings.element
update_fields = OxmlElement("w:updateFields")
update_fields.set(qn("w:val"), "true")
settings.append(update_fields)

# ============================== 封面（与模板一致） ==============================
para("", indent=False, after=0, line=28)
para("江西理工大学工业软件学院", indent=False, align="center", size=26, cn=COVER_FONT, en=COVER_FONT, after=6, line=34)
para("", indent=False, after=0, line=28)
para("《Java Web应用》", indent=False, align="center", size=36, bold=False, cn=CN_HEAD, en=CN_HEAD, after=2, line=44)
para("课程设计报告", indent=False, align="center", size=36, bold=False, cn=CN_HEAD, en=CN_HEAD, after=4, line=44)
para("2026-2027学年第一学期", indent=False, align="center", size=18, cn=CN_BODY, en=EN, after=0, line=26)
para("", indent=False, after=0, line=24)
para("", indent=False, after=0, line=24)
para("", indent=False, after=0, line=24)
para("", indent=False, after=0, line=20)
para("", indent=False, after=0, line=20)
para("", indent=False, after=0, line=20)
para("", indent=False, after=0, line=20)

# 封面信息表
cover = doc.add_table(rows=8, cols=2)
cover.style = "Table Grid"
cover.alignment = WD_TABLE_ALIGNMENT.CENTER
cover.autofit = False
COVER_ROWS = [
    ("课程名称：", "Java Web应用", 1.15),
    ("题目：", "大学成绩管理系统", 1.15),
    ("专业班级：", "", 1.15),
    ("姓名：", "", 1.15),
    ("学号：", "", 1.15),
    ("指导教师：", "刘廷苍", 1.15),
    ("", "", 0.6),
]
for ri, (label, value, h) in enumerate(COVER_ROWS):
    row = cover.rows[ri]
    row.height = Cm(h)
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for ci, text in enumerate((label, value)):
        cell = row.cells[ci]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        set_run_font(r, size=16, en=EN)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(3.6 if ci == 0 else 8.4)
cover.columns[0].width = Cm(3.6)
cover.columns[1].width = Cm(8.4)
date_row = cover.rows[7]
date_row.height = Cm(0.95)
date_row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
merged = date_row.cells[0].merge(date_row.cells[1])
merged.text = ""
p = merged.paragraphs[0]
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.line_spacing = 1.25
r = p.add_run("2026年12月31日")
set_run_font(r, size=14, cn=CN_HEAD, en=CN_HEAD)
merged.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
doc.add_page_break()

# ============================== 目录 ==============================
para("目  录", indent=False, align="center", size=16, bold=True, cn=CN_HEAD, en=CN_HEAD, after=10, line=24)
render_toc()
doc.add_page_break()

# ============================== 一 引言 ==============================
h1("一 引言")
h2("1.1 项目介绍")
para(
    "高校成绩管理涉及管理员、教师、学生等多个角色，以及学院、专业、班级、学期、课程、教学班等多层组织与业务数据，"
    "具有数据量大、业务流程环环相扣、权限要求严格等特点。传统依靠纸质表格或 Excel 管理的方式容易出现成绩录入错误、"
    "审核流转不及时、查询统计困难、历史学期数据难以留存等问题。开发一套适合高校教学场景的成绩管理系统，"
    "将成绩的录入、审核、查询、统计与基础数据维护统一到信息系统中，可以提高教务工作效率、保证成绩数据的准确性与可追溯性。"
)
para(
    "本课题“大学成绩管理系统”按照《Java Web应用》课程设计任务书要求，使用 Spring Boot 4 与 Vue 3 完成前后端分离系统的设计与实现，"
    "并补充数据库脚本、测试数据以及 Docker 部署方案，力求覆盖成绩管理核心业务的全流程。项目源代码已托管至 GitHub："
    "https://github.com/05czx/grade-management-system。"
)
para("系统的主要设计目标如下：")
for t in [
    "实现管理员、教师、学生三类角色的登录认证与基于角色的访问控制（RBAC），保证数据安全；",
    "建立符合高校实际业务的数据库结构（多学院、多专业、多班级、多课程、多学期）；",
    "实现教师端成绩录入、自动计算总评（平时 40% + 期末 60%）、保存草稿与提交审核；",
    "实现管理员端按专业/班级/课程/学期等多条件分页查询、成绩审核（通过/驳回）、成绩统计与导出；",
    "实现学生端个人成绩单、GPA 计算、成绩分布与趋势图表；",
    "实现专业、班级、课程、用户等基础数据管理；",
    "提供响应式的前端界面与现代化的交互设计（侧边栏折叠、面包屑、用户信息等）；",
    "提供 Docker Compose 部署方案，并已在 Windows 11 + Docker Desktop 环境完成实际部署验证。",
]:
    bullet(t)
h2("1.2 系统开发环境")
para("系统采用前后端分离架构，后端为 Java 17 + Spring Boot 4，前端为 Vue 3 + Vite，数据库为 MySQL 8.0，主要开发环境与技术栈如下表所示。")
caption("表 1-1 开发环境与主要技术栈")
add_table(
    ["类别", "技术 / 工具", "版本", "用途"],
    [
        ["后端语言", "Java", "17 (Temurin)", "后端运行环境"],
        ["后端框架", "Spring Boot", "4.2.1", "Web 服务、自动配置、依赖管理"],
        ["持久层", "MyBatis-Plus", "3.5.19", "ORM、分页插件、条件构造器"],
        ["安全框架", "Spring Security", "7.x（随 Boot）", "认证授权、方法级权限、密码编码"],
        ["令牌", "JJWT", "0.12.6", "JWT 生成与解析（HS256）"],
        ["数据库", "MySQL", "8.0", "业务数据存储"],
        ["构建工具", "Maven", "3.9.x", "后端依赖管理与打包"],
        ["前端框架", "Vue", "3.5.48", "Composition API 组件开发"],
        ["前端构建", "Vite", "8.4.6", "开发服务器与生产构建"],
        ["UI 组件库", "Element Plus", "2.14.10", "界面组件与图标"],
        ["状态管理", "Pinia", "3.0.4", "用户登录状态管理"],
        ["前端路由", "Vue Router", "4.6.5", "路由、守卫、History 模式"],
        ["HTTP 客户端", "Axios", "1.23.0", "请求封装与拦截器"],
        ["图表", "ECharts", "6.1.0", "成绩趋势图、成绩分布图"],
        ["部署", "Docker / Compose / Nginx", "29.10.2 / v5.8.1 / stable-alpine", "容器化部署与反向代理"],
    ],
    widths=[2.3, 3.4, 3.3, 5.5],
    center_cols=[0, 1, 2],
)
para("开发与测试环境：Windows 11（64 位）；JDK 17.0.20；Maven 3.9.16；MySQL 8.0.41（Docker 容器内为 MySQL 8.0.46）；Node.js 24.21.0 + pnpm 11.7.0；Docker Desktop 29.10.2（WSL 3.0.5、Docker Compose v5.8.1）；浏览器为 Microsoft Edge。")
h2("1.3 主要技术与工具简介")
for t in [
    "Spring Boot 4：Spring 生态的快速开发框架，提供自动配置、依赖管理和内嵌 Tomcat，用于构建 RESTful 后端服务；",
    "Spring Security + JWT：基于 Spring Security 7 实现无状态认证与 RBAC 权限控制，登录成功后签发 HS256 JWT，后续请求通过过滤器校验令牌并回查数据库中的用户状态，配合 @PreAuthorize 实现方法级角色控制；",
    "MyBatis-Plus：在 MyBatis 基础上提供通用 CRUD、条件构造器与分页插件，配合自定义 Mapper XML 完成多表关联查询与统计 SQL；",
    "MySQL 8.0：关系型数据库，使用 InnoDB 存储引擎与 utf8mb4 字符集，通过主键、唯一约束、外键、CHECK 约束保证数据完整性；",
    "Vue 3（Composition API）+ Vite：前端框架与构建工具，采用 <script setup> 编写单文件组件，Vite 提供快速开发服务器与生产构建；",
    "Element Plus 与图标库：提供表格、表单、对话框、分页、消息提示等成熟组件，用于快速搭建现代 Web 界面；",
    "Pinia 与 Vue Router：Pinia 管理登录用户状态；Vue Router 使用 History 模式并实现路由守卫、角色动态菜单与 403/404 页面；",
    "Axios：封装请求/响应拦截器，自动携带 JWT、统一解包后端 Result、处理 401/403 并支持 CSV 文件下载；",
    "ECharts 6：用于学生成绩查询页的学期平均分/GPA 趋势折线图与成绩分布环形图，采用按需引入的 tree-shaking 方式减小打包体积；",
    "Docker、Docker Compose 与 Nginx：通过多阶段 Dockerfile 构建后端与前端镜像，使用 Compose 编排 MySQL、后端、Nginx 前端三个服务；Nginx 负责托管前端静态资源、History 路由回退与 /api 反向代理。",
]:
    bullet(t)

# ============================== 二 需求分析 ==============================
h1("二 需求分析")
h2("2.1 功能需求")
para("系统包含管理员（ADMIN）、教师（TEACHER）、学生（STUDENT）三类角色。不同角色登录后进入不同的功能菜单，后端接口同样按角色进行方法级权限校验。")
caption("表 2-1 系统角色及职责")
add_table(
    ["角色", "主要职责", "系统权限范围"],
    [
        ["管理员", "维护基础数据、查询审核成绩、统计分析", "基础数据（专业/班级/课程/用户）管理；成绩多条件查询、批量审核、统计与导出；查看全部成绩数据"],
        ["教师", "录入并提交本人授课教学班的成绩", "查询本人所授教学班与学生名单；录入/修改平时、期末成绩（自动计算总评）；提交审核"],
        ["学生", "查询本人成绩与学业情况", "查看本人各学期成绩单；查看 GPA 与成绩分布/趋势图表；仅能访问审核通过的成绩"],
    ],
    widths=[1.9, 4.2, 8.0],
    center_cols=[0],
)
para("各角色的功能需求如下：")
for t in [
    "管理员端：登录与获取当前用户信息；专业、班级、课程、用户等基础数据的分页查询与维护（新增、修改、删除、启停、重置密码等）；成绩多条件分页查询（按专业、班级、课程、学期、教学班、审核状态以及学号/姓名关键字）；对待审核成绩进行单条或批量“通过/驳回”，驳回时必须填写意见；成绩统计（平均分、最高分、最低分、及格率、优秀率、分数段分布、按教学班汇总）；导出当前筛选条件下的成绩明细与统计报表（CSV）；",
    "教师端：查询本人所授教学班列表（含选课人数、成绩审核进度）；查看教学班学生名单及已有成绩；批量录入/修改平时与期末成绩并实时计算总评；保存为草稿；已审核通过的成绩不可修改；提交审核（要求所有选课学生均已录入完整成绩）；可添加正常/重修/补考学生（补考只需填写补考成绩，总评=补考成绩），可修改修读类型（正常/重修）与成绩备注（补考、重修、缓考、缺考、作弊等），可移除未通过审核的学生；",
    "学生端：查看个人各学期成绩单（仅展示审核通过的课程成绩，可按学期筛选）；查看总 GPA 与各学期 GPA（4.0 制、学分加权）；查看成绩分布（优秀/良好/中等/及格/不及格）与各学期平均分/GPA 趋势图。",
]:
    bullet(t)
para("成绩业务采用“教师录入—提交审核—管理员审核—教师修改重提”的闭环流程，成绩审核状态定义如下表。")
caption("表 2-2 成绩审核状态说明")
add_table(
    ["状态值", "状态名称", "说明"],
    [
        ["0", "未提交（草稿）", "教师已保存成绩但尚未提交审核；修改已保存成绩后回到该状态"],
        ["1", "待审核", "教师已提交，等待管理员审核；审核期间教师可修改但会回到草稿状态"],
        ["2", "已通过", "管理员审核通过，成绩锁定，教师不可再修改；学生端可见该成绩"],
        ["3", "已驳回", "管理员驳回并填写审核意见，教师修改后可重新提交审核"],
    ],
    widths=[1.6, 2.8, 9.6],
    center_cols=[0, 1],
)
para(
    "成绩总评成绩按“平时成绩 × 40% + 期末成绩 × 60%”计算，四舍五入保留两位小数；平时、期末成绩取值范围均为 0~100。"
    "教师提交审核前，系统校验教学班所有在选学生均已录入平时、期末成绩；审核通过后成绩被锁定，学生端成绩单与 GPA 等统计仅基于审核通过（audit_status = 2）的成绩。"
)
h2("2.2 非功能需求（性能、安全性、可用性等）")
for t in [
    "安全性：密码使用 BCrypt 加密存储（36 个演示账号各自使用独立盐值）；JWT 无状态认证（默认 24 小时有效）；方法级权限控制；接口层面的角色与数据归属校验（教师只能操作本人教学班，学生只能查询本人数据）；",
    "性能：列表接口使用 MyBatis-Plus 分页插件与索引查询，常用接口在本机 Docker 环境经 Nginx 访问耗时约 30~170ms（见 5.3 节）；前端静态资源由 Nginx 托管并启用 Gzip 与长缓存；",
    "可用性：界面采用现代 Web 设计，支持侧边栏折叠、面包屑导航、顶部用户信息、响应式布局（宽度 <992px 侧边栏自动折叠，登录页在窄屏下隐藏品牌区），适配主流 PC 屏幕；",
    "可维护性：后端分层清晰（controller / service / mapper / entity / dto / vo / config / security / utils / common），前端按页面、接口、状态管理划分模块；",
    "一致性：数据库通过外键、唯一约束、CHECK 约束保证数据完整性；成绩录入自动计算总评；测试数据与业务状态一致；",
    "可部署性：提供 Dockerfile、docker-compose.yml 与 Nginx 配置，一键部署 MySQL、后端与前端三个服务，并支持数据卷持久化。",
]:
    bullet(t)

# ============================== 三 系统设计 ==============================
h1("三 系统设计")
h2("3.1 系统总体结构")
para(
    "系统采用前后端分离的 B/S 架构：浏览器端运行 Vue 3 单页应用；开发环境下由 Vite 开发服务器提供页面并把 /api 请求代理到后端；"
    "生产/容器环境下由 Nginx 托管前端静态资源，并把 /api/ 请求反向代理到 Spring Boot 后端；后端通过 MyBatis-Plus 访问 MySQL 8 数据库。"
)
caption("表 3-1 系统分层结构")
add_table(
    ["层次", "组成", "主要职责"],
    [
        ["表现层", "Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts", "页面渲染、路由与菜单权限、状态管理、图表展示、接口请求"],
        ["应用层", "Spring Boot 4 + Spring Security + JWT + MyBatis-Plus", "登录认证、RBAC 权限控制、成绩业务与基础数据业务、统一响应与异常处理"],
        ["数据层", "MySQL 8.0（InnoDB，utf8mb4）", "存储用户、组织、课程、教学班、选课、成绩等 12 张业务表"],
        ["部署层", "Docker / Docker Compose / Nginx", "容器化构建、服务编排、反向代理与静态资源托管"],
    ],
    widths=[1.8, 5.8, 6.6],
    center_cols=[0],
)
para("后端按标准分层组织，包结构如下表所示。")
caption("表 3-2 后端包结构说明")
add_table(
    ["包路径", "职责说明"],
    [
        ["com.university.grade.controller", "REST 控制器：AuthController、TeacherGradeController、AdminGradeController、StudentGradeController、AdminBasicController、HealthController 等"],
        ["com.university.grade.service / service.impl", "业务接口与实现：认证、教师端成绩、管理员端成绩、学生端成绩、基础数据管理"],
        ["com.university.grade.mapper", "MyBatis-Plus Mapper 接口（12 个实体的 BaseMapper）及关联查询方法"],
        ["com.university.grade.entity", "与 12 张数据表对应的实体类（MyBatis-Plus 注解映射）"],
        ["com.university.grade.dto / vo", "请求参数对象（登录、成绩保存、审核、查询、基础数据等）与响应视图对象"],
        ["com.university.grade.config", "Spring Security、跨域、MyBatis-Plus、JWT 属性等配置类"],
        ["com.university.grade.security", "LoginUser（UserDetails）、UserDetailsServiceImpl、JwtAuthenticationFilter"],
        ["com.university.grade.utils", "JwtUtils、GradeUtils（总评/绩点/分布计算）"],
        ["com.university.grade.common", "统一响应 Result、分页 PageResult、业务异常与全局异常处理器"],
        ["src/main/resources/mapper", "MyBatis XML：多表关联查询、分页查询、统计 SQL"],
    ],
    widths=[5.6, 8.6],
)
h2("3.2 功能模块划分与设计")
para("系统按业务划分为认证授权、教师成绩管理、管理员成绩管理、学生成绩查询、基础数据管理等功能模块，前后端通过 RESTful 接口交互。")
h3("3.2.1 表现层设计（接口设计）")
para("表现层分为后端 REST 接口与前端页面两部分。后端所有 JSON 接口统一返回 Result<T> 结构：code 为状态码（200 表示成功），message 为提示信息，data 为业务数据；分页接口的 data 为 PageResult<T>（records、total、pageNum、pageSize、pages）。未登录或令牌失效返回 401，权限不足返回 403。")
code_block(
    "public record Result<T>(int code, String message, T data) {\n"
    "    public static <T> Result<T> success(T data) { return new Result<>(200, \"操作成功\", data); }\n"
    "    public static <T> Result<T> error(int code, String message) { return new Result<>(code, message, null); }\n"
    "}\n"
    "public record PageResult<T>(List<T> records, long total, long pageNum, long pageSize, long pages) { ... }"
)
caption("表 3-3 认证与成绩相关接口设计")
add_table(
    ["模块", "方法", "路径", "权限", "说明"],
    [
        ["认证", "POST", "/api/auth/login", "匿名", "账号密码登录，返回 token 与 userInfo"],
        ["认证", "GET", "/api/auth/me", "已登录", "获取当前登录用户信息"],
        ["认证", "POST", "/api/auth/logout", "已登录", "退出登录提示（前端清理本地令牌）"],
        ["健康检查", "GET", "/api/health", "匿名", "返回服务状态，用于 Docker 健康检查"],
        ["教师", "GET", "/api/teacher/teaching-classes?semesterId=", "TEACHER", "查询本人所授教学班（含选课人数与审核进度）"],
        ["教师", "GET", "/api/teacher/teaching-classes/{id}/students", "TEACHER", "查询教学班学生名单及已有成绩"],
        ["教师", "POST", "/api/teacher/grades/save", "TEACHER", "批量录入/修改平时与期末成绩，自动计算总评"],
        ["教师", "POST", "/api/teacher/grades/submit", "TEACHER", "提交教学班草稿/已驳回成绩进入待审核"],
        ["教师", "GET", "/api/teacher/teaching-classes/{id}/available-students", "TEACHER", "可添加学生选项（在读且未在本教学班，支持学号/姓名搜索）"],
        ["教师", "POST", "/api/teacher/teaching-classes/{id}/students", "TEACHER", "添加学生（正常/重修/补考），补考与重修自动生成成绩草稿"],
        ["教师", "DELETE", "/api/teacher/teaching-classes/{id}/students/{studentId}", "TEACHER", "移除学生（同时删除未通过审核的成绩；已通过不可移除）"],
        ["管理员", "GET", "/api/admin/grades/page", "ADMIN", "多条件分页查询成绩（含成绩类型筛选）"],
        ["管理员", "POST", "/api/admin/grades/audit", "ADMIN", "批量审核（APPROVE / REJECT + 意见）"],
        ["管理员", "GET", "/api/admin/grades/statistics", "ADMIN", "成绩统计（仅审核通过）"],
        ["管理员", "GET", "/api/admin/grades/export", "ADMIN", "导出成绩明细 CSV（UTF-8 BOM）"],
        ["管理员", "GET", "/api/admin/grades/statistics/export", "ADMIN", "导出按教学班统计 CSV"],
        ["管理员", "GET", "/api/admin/grades/filter-options", "ADMIN", "专业/班级/课程/学期筛选选项"],
        ["学生", "GET", "/api/student/grades/transcript?semesterId=", "STUDENT", "本人成绩单（仅审核通过）"],
        ["学生", "GET", "/api/student/grades/gpa?semesterId=", "STUDENT", "总 GPA 与各学期 GPA"],
        ["学生", "GET", "/api/student/grades/distribution?semesterId=", "STUDENT", "成绩分布与平均/最高/最低分"],
    ],
    widths=[1.5, 1.2, 5.2, 1.4, 5.0],
    center_cols=[0, 1, 3],
)
caption("表 3-4 基础数据管理接口设计（均要求 ADMIN 角色）")
add_table(
    ["模块", "接口", "说明"],
    [
        ["选项", "GET /api/admin/basic/options", "学院/专业/班级/教师下拉选项"],
        ["专业", "GET /api/admin/majors/page；POST /api/admin/majors；PUT/DELETE /api/admin/majors/{id}", "分页查询、新增、修改、删除（有班级时禁止删除）"],
        ["班级", "GET /api/admin/classes/page；POST /api/admin/classes；PUT/DELETE /api/admin/classes/{id}", "分页查询、新增、修改、删除（有学生或被教学班引用时禁止删除）"],
        ["课程", "GET /api/admin/courses/page；POST /api/admin/courses；PUT/DELETE /api/admin/courses/{id}", "分页查询、新增、修改、删除（已开设教学班时禁止删除）"],
        ["用户", "GET /api/admin/users/page；POST /api/admin/users；PUT /api/admin/users/{id}；PUT .../reset-password", "分页查询（不返回密码）、新增、修改基本信息与启停、重置密码为 123456"],
    ],
    widths=[1.3, 7.6, 5.3],
    center_cols=[0],
)
para("前端页面与路由按角色划分，菜单由路由 meta.roles 动态过滤生成，路由守卫完成未登录跳转、角色校验与 403/404 处理。")
caption("表 3-5 前端页面与路由设计")
add_table(
    ["页面", "路由", "可见角色", "说明"],
    [
        ["登录页", "/login", "匿名", "品牌展示 + 登录表单、演示账号一键填充、表单校验"],
        ["首页", "/dashboard", "全部", "欢迎横幅、按角色展示功能入口卡片"],
        ["成绩查询与审核", "/admin/grades", "ADMIN", "多条件筛选、分页表格、详情弹窗、批量审核、导出"],
        ["成绩统计", "/admin/statistics", "ADMIN", "KPI 卡片、分数段分布、按教学班统计、导出"],
        ["基础数据管理", "/admin/basic", "ADMIN", "专业/班级/课程/用户四个 Tab 的维护"],
        ["成绩录入", "/teacher/grades", "TEACHER", "教学班选择、学生表格、实时总评、保存/提交审核"],
        ["我的成绩", "/student/grades", "STUDENT", "KPI 卡片、ECharts 趋势图/分布图、成绩单"],
        ["403 / 404", "/403、任意未匹配路径", "全部", "无权限提示 / 页面不存在提示"],
    ],
    widths=[2.4, 2.6, 1.6, 7.6],
    center_cols=[0, 1, 2],
)
h3("3.2.2 业务层设计（核心业务逻辑、方法实现）")
para("后端业务层按模块划分为 5 个 Service 接口及其实现类，主要职责如下表。")
caption("表 3-6 业务层服务类及核心职责")
add_table(
    ["Service 接口", "实现类", "核心职责"],
    [
        ["AuthService", "AuthServiceImpl", "登录认证（AuthenticationManager + BCrypt）、签发 JWT、更新最后登录时间、返回用户信息"],
        ["TeacherGradeService", "TeacherGradeServiceImpl", "查询本人教学班与学生名单；批量保存成绩（校验归属、已通过锁定、修改回草稿）；提交审核（校验全员已录入、0/3 → 1）"],
        ["AdminGradeService", "AdminGradeServiceImpl", "多条件分页查询；批量审核（仅待审核、驳回必填意见）；统计；CSV 导出；筛选选项"],
        ["StudentGradeService", "StudentGradeServiceImpl", "成绩单（仅通过）；GPA（4.0 制、学分加权，含各学期 GPA）；成绩分布"],
        ["AdminBasicService", "AdminBasicServiceImpl", "专业/班级/课程/用户的分页、增删改查、删除引用保护、用户创建（同步教师/学生档案）、重置密码"],
    ],
    widths=[2.9, 3.3, 8.0],
)
para("核心业务规则：① 教师只能操作本人授课的教学班；② 已审核通过（2）的成绩不可修改，修改待审核或已驳回成绩会清空审核信息并回到草稿状态；③ 提交审核要求所有在选学生均已录入完整的平时、期末成绩（备注为“补考”的记录允许无平时成绩，只需补考（期末）成绩与总评）；④ 管理员仅可审核待审核（1）记录，通过后置为已通过（2）并记录审核人、审核时间与意见，驳回必须填写意见（3）；⑤ 删除专业/班级/课程前检查引用关系并在被引用时禁止删除；⑥ 用户创建时按角色同步创建教师或学生档案，密码 BCrypt 加密，初始密码默认 123456，用户列表不返回密码字段；⑦ 补考记录总评 = 补考（期末）成绩，正常/重修记录总评 = 平时×40% + 期末×60%；⑧ 教师可为教学班添加正常、重修或补考学生（重修标记选课 is_retake=1、补考生成备注为“补考”的成绩草稿），可修改修读类型与成绩备注，可移除未通过审核的学生。")
para("认证授权模块通过 @PreAuthorize 在 Controller 上声明角色权限，并在业务层进一步校验数据归属。示例：")
code_block(
    "@PreAuthorize(\"hasRole('TEACHER')\")\n"
    "@PostMapping(\"/grades/save\")\n"
    "public Result<Void> saveGrades(@AuthenticationPrincipal LoginUser loginUser,\n"
    "                              @Valid @RequestBody GradeSaveRequest request) {\n"
    "    teacherGradeService.saveGrades(loginUser.getId(), request);\n"
    "    return Result.success(\"成绩保存成功\", null);\n"
    "}\n"
    "// 管理员：@PreAuthorize(\"hasRole('ADMIN')\")   学生：@PreAuthorize(\"hasRole('STUDENT')\")"
)
h3("3.2.3 持久层设计（Mapper接口）")
para("持久层包含 12 个与数据表对应的实体类及 Mapper 接口（均继承 MyBatis-Plus 的 BaseMapper），复杂关联查询与统计通过 Mapper XML 实现。")
caption("表 3-7 实体类与 Mapper 接口")
add_table(
    ["实体类 / Mapper", "对应数据表", "说明"],
    [
        ["SysUser / SysUserMapper", "sys_user", "用户账号、BCrypt 密码、角色、状态、最后登录时间"],
        ["College / CollegeMapper", "college", "学院代码、名称、状态"],
        ["Teacher / TeacherMapper", "teacher", "教师工号、所属学院、职称、入职日期、状态"],
        ["Major / MajorMapper", "major", "专业代码、名称、所属学院、学制"],
        ["ClassInfo / ClassInfoMapper", "class_info", "行政班级编号、名称、专业、年级、班号、班主任"],
        ["Student / StudentMapper", "student", "学生学号、班级、入学年份、学籍状态"],
        ["Semester / SemesterMapper", "semester", "学年、学期、起止日期、是否当前学期"],
        ["Course / CourseMapper", "course", "课程编号、名称、开课学院、性质、学分、学时、考核方式"],
        ["TeachingClass / TeachingClassMapper", "teaching_class", "教学班编号、课程、教师、学期、容量、上课时间地点"],
        ["TeachingClassClass / TeachingClassClassMapper", "teaching_class_class", "教学班面向的行政班级（联合主键）"],
        ["Enrollment / EnrollmentMapper", "enrollment", "学生选课记录、是否重修、选课状态"],
        ["Grade / GradeMapper", "grade", "平时/期末/总评、录入教师、审核状态、审核人、审核意见等"],
    ],
    widths=[5.2, 3.4, 5.6],
)
para("除通用 CRUD 外，自定义 Mapper 方法包括：TeachingClassMapper.selectTeacherTeachingClasses（查询教师所授教学班及选课/审核进度统计）；GradeMapper.selectStudentsByTeachingClass（教学班学生名单与成绩）、selectAdminGradePage / selectAdminGradeList（多表关联多条件分页/列表）、selectStudentTranscript（学生成绩单，仅 audit_status=2）、selectGradeStatistics（总体统计与分数段）、selectTeachingClassStatistics（按教学班分组统计）。Mapper XML 位于 src/main/resources/mapper/。")
h2("3.3 数据库设计")
h3("3.3.1 E-R图")
para("数据库采用 MySQL 8.0（InnoDB、utf8mb4）。系统主要实体及其联系如下图所示（图中列出主要字段，完整字段见 3.3.2 节数据表结构）。")
add_image("er-diagram.png", "图 3-1 大学成绩管理系统 E-R 图（主要实体及联系）", width=14.0)
caption("表 3-8 主要实体关系说明")
add_table(
    ["关系", "说明"],
    [
        ["学院 1 : N 专业", "一个学院可设置多个专业（major.college_id）"],
        ["学院 1 : N 课程 / 教师", "课程归属开课学院；教师归属所在学院"],
        ["专业 1 : N 行政班级", "一个专业下按年级、班号划分多个班级（class_info.major_id）"],
        ["行政班级 1 : N 学生", "学生属于某个行政班级（student.class_id）"],
        ["用户 1 : 1 教师 / 学生档案", "sys_user 统一存登录账号与角色，teacher / student 通过 user_id 关联档案"],
        ["课程 1 : N 教学班", "同一课程在不同学期可开设多个教学班（teaching_class.course_id）"],
        ["教师 1 : N 教学班", "一名教师可讲授多个教学班（teaching_class.teacher_id）"],
        ["学期 1 : N 教学班", "教学班归属具体学年学期（semester_id，并冗余 academic_year、term）"],
        ["教学班 N : M 行政班级", "通过 teaching_class_class 记录教学班面向的行政班级"],
        ["学生 N : M 教学班（选课）", "enrollment 记录学生选课、选课时间、是否重修、选课状态"],
        ["教学班 1 : N 成绩", "grade 记录每个学生在教学班的平时/期末/总评成绩、录入教师与审核信息；同一教学班同一学生唯一"],
    ],
    widths=[4.4, 9.8],
)
h3("3.3.2 数据表结构")
para("数据库名为 grade_management，字符集为 utf8mb4，排序规则为 utf8mb4_0900_ai_ci，存储引擎为 InnoDB，共 12 张表。字段结构及约束如下（字段注释与 sql/01_schema.sql 保持一致）。")
para("数据表总览：sys_user（用户表）、college（学院表）、teacher（教师信息表）、major（专业表）、class_info（行政班级表）、student（学生信息表）、semester（学期表）、course（课程表）、teaching_class（教学班表）、teaching_class_class（教学班授课对象表）、enrollment（选课表）、grade（成绩表）。")


# ----------------------------- 解析 schema -----------------------------
def parse_schema(path):
    text = open(path, encoding="utf-8").read()
    pat = re.compile(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE=.*?COMMENT='((?:[^']|'')*)';", re.S)
    tables = []
    for m in pat.finditer(text):
        tname = m.group(1)
        body = m.group(2)
        tcomment = m.group(3).replace("''", "'")
        cols = []
        cons = []
        for raw in body.split("\n"):
            s = raw.strip()
            if not s:
                continue
            if s.startswith(("PRIMARY KEY", "UNIQUE KEY", "KEY ", "CONSTRAINT")):
                cons.append(s.rstrip(","))
                continue
            cm = re.match(r"^([a-z_][a-z0-9_]*)\s+(.*)$", s)
            if not cm:
                continue
            name, rest = cm.group(1), cm.group(2)
            depth = 0
            inq = False
            i = 0
            while i < len(rest):
                ch = rest[i]
                if inq:
                    if ch == "'":
                        inq = False
                else:
                    if ch == "'":
                        inq = True
                    elif ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                    elif ch.isspace() and depth == 0:
                        break
                i += 1
            ctype = rest[:i]
            rem = rest[i:].strip()
            if rem.startswith("UNSIGNED"):
                ctype += " UNSIGNED"
                rem = rem[len("UNSIGNED"):].strip()
            not_null = "NOT NULL" in rem
            dm = re.search(r"\bDEFAULT\s+('(?:[^']|'')*'|[^\s,]+)", rem)
            default = dm.group(1).strip("'") if dm else ""
            if default.upper() == "NULL":
                default = ""
            com = re.search(r"COMMENT\s+'((?:[^']|'')*)'", rem)
            comment = com.group(1).replace("''", "'") if com else ""
            if "AUTO_INCREMENT" in rem:
                comment = (comment + "（自增）") if comment else "自增主键"
            cols.append((name, ctype, "否" if not_null else "是", default, comment))
        tables.append({"name": tname, "comment": tcomment, "cols": cols, "cons": cons})
    return tables


SCHEMA_TEXT = open(SCHEMA, encoding="utf-8").read()


def constraint_summary(cons):
    lines = []
    pk = None
    uniques, keys, fks, checks = [], [], [], []
    for c in cons:
        m = re.match(r"PRIMARY KEY \(([^)]*)\)", c)
        if m:
            pk = m.group(1).replace("`", "")
            continue
        m = re.match(r"UNIQUE KEY (\w+) \(([^)]*)\)", c)
        if m:
            uniques.append(f"{m.group(1)}({m.group(2).replace('`', '')})")
            continue
        m = re.match(r"KEY (\w+) \(([^)]*)\)", c)
        if m:
            keys.append(f"{m.group(1)}({m.group(2).replace('`', '')})")
            continue
        m = re.match(r"CONSTRAINT (\w+) FOREIGN KEY \(([^)]*)\) REFERENCES (\w+) \(([^)]*)\)(.*)", c)
        if m:
            tail = m.group(5).strip()
            tail = tail.replace("ON DELETE", "删除时").replace("ON UPDATE", "更新时")
            fks.append(f"{m.group(1)}：{m.group(2).replace('`', '')} → {m.group(3)}({m.group(4).replace('`', '')})，{tail}")
            continue
        m = re.match(r"CONSTRAINT (\w+) CHECK \((.*)\)", c)
        if m:
            checks.append(f"{m.group(1)}：{m.group(2)}")
    if pk:
        lines.append("主键：" + pk)
    if uniques:
        lines.append("唯一约束：" + "、".join(uniques))
    if keys:
        lines.append("索引：" + "、".join(keys))
    if fks:
        lines.append("外键：" + "；".join(fks))
    if checks:
        lines.append("CHECK 约束：" + "；".join(checks))
    return lines


schema_tables = parse_schema(SCHEMA)
print("parsed tables:", len(schema_tables), "cols:", sum(len(t["cols"]) for t in schema_tables))

for idx, t in enumerate(schema_tables, start=1):
    sub_title(f"（{idx}）{t['name']}（{t['comment']}）")
    caption(f"表 3-{idx + 8} {t['name']} 表结构")
    add_table(
        ["字段名", "类型", "允许空", "默认值", "说明"],
        [[c[0], c[1], c[2], c[3], c[4]] for c in t["cols"]],
        widths=[2.6, 2.6, 1.4, 2.9, 4.7],
        font_size=8.5,
        center_cols=[2, 3],
    )
    for line in constraint_summary(t["cons"]):
        para(line, indent=False, size=9, line=14)
para("说明：全部表均使用 InnoDB 引擎与 utf8mb4 字符集；主键为 BIGINT UNSIGNED 自增（teaching_class_class 为联合主键）；外键采用 ON DELETE RESTRICT 防止误删历史数据；成绩审核状态、成绩范围、学期取值、学分范围等通过 CHECK 约束限制；常用查询字段已建立索引。完整建表脚本见附录 2 与 sql/01_schema.sql。")
para("测试数据设计：测试数据脚本为 sql/02_data.sql，模拟 4 个学院、3 个专业（计算机科学与技术、软件工程、数据科学与大数据技术）、6 个行政班级（每专业 2 个班、每班 5 人）、10 门课程、3 个学期、18 个教学班（含 3 个重修班）、40 条教学班授课对象、175 条选课记录与 173 条成绩记录。数据规模与业务状态覆盖如下：")
caption("表 3-21 测试数据规模")
add_table(
    ["数据表", "记录数", "说明"],
    [
        ["sys_user", "36", "管理员 1 名、教师 5 名（T1001~T1005）、学生 30 名"],
        ["college / major / class_info", "4 / 3 / 6", "4 个学院，3 个专业，每个专业 2 个班级"],
        ["teacher / student", "5 / 30", "教师 5 名，学生 30 名（每班 5 人）"],
        ["semester", "3", "2024-2025学年第二学期（历史）、2025-2026学年第一学期（当前）、2025-2026学年第二学期（未来）"],
        ["course", "10", "高数、大英、C 语言、数据结构、数据库原理、软件工程导论、计算机网络、Python、大数据导论、概率论与数理统计"],
        ["teaching_class / teaching_class_class", "18 / 40", "上学期 9 个、本学期常规 6 个、本学期重修班 3 个；教学班面向的行政班级关联"],
        ["enrollment", "175", "选课记录，其中 5 条为重修选课（is_retake = 1）"],
        ["grade", "173", "成绩记录（含 2 条已选课但尚未录入的成绩）"],
    ],
    widths=[4.3, 1.8, 8.1],
    center_cols=[0, 1],
)
para("演示账号（密码明文均为 123456，数据库中以 BCrypt 密文存储，36 个账号各自使用独立随机盐值）：")
caption("表 3-22 演示账号")
add_table(
    ["角色", "账号", "说明"],
    [
        ["管理员", "admin", "系统管理员，可管理基础数据、审核成绩、查看统计"],
        ["教师", "T1001 ~ T1005", "T1001 张明华、T1002 李静、T1003 赵晓梅、T1004 王雅琪、T1005 陈立新"],
        ["学生", "2023010101 ~ 2023030205", "六个班级的学号（如 2023010101 王浩然）"],
    ],
    widths=[1.8, 4.0, 9.2],
    center_cols=[0],
)
para("成绩业务状态覆盖（总评 = 平时 × 40% + 期末 × 60%，全量成绩记录公式校验偏差为 0）：")
caption("表 3-23 成绩业务状态覆盖")
add_table(
    ["业务场景", "数据量 / 示例"],
    [
        ["待审核（audit_status = 1）", "22 条：数据库原理-计科 10 条、Python-软工 10 条、重修班待审核 2 条"],
        ["已通过（audit_status = 2）", "148 条：历史学期全部成绩及本学期已审核通过的常规课程与重修课程"],
        ["已驳回（audit_status = 3）", "2 条：C语言程序设计-软工2301/2302 中朱婉婷、林晓彤（附审核意见）"],
        ["未提交草稿（audit_status = 0）", "1 条：数据库原理重修班高志远已保存未提交"],
        ["未录入成绩", "2 条选课记录无成绩：C语言程序设计-软工2301/2302 中郭子墨、何欣怡"],
        ["不及格并重修", "5 人：陈梓涵/周子轩（数据结构）、马天宇/高志远（数据库原理）、曹雨萱（Python），对应重修选课 is_retake=1、成绩备注“重修”"],
        ["补考记录", "3 条：李思远、罗浩宇（大学英语(一)）、曾雅婷（大数据导论），平时成绩为空、期末=总评=60，remark=补考"],
    ],
    widths=[4.2, 10.0],
)
h2("3.4 界面设计")
para("系统采用现代 Web 界面设计风格，整体为浅色内容区 + 深色侧边栏布局：侧边栏宽 220px，可折叠为 64px（折叠状态保存到 localStorage，窗口宽度小于 992px 时自动折叠）；顶部栏包含面包屑、角色标签、用户头像与下拉菜单（账号、返回首页、退出登录）；内容区使用 Element Plus 卡片、表格、表单与对话框组件，并带路由切换过渡动画。")
para("登录页采用左侧品牌展示 + 右侧登录表单的卡片式布局，提供演示账号一键填充（管理员 admin、教师 T1001、学生 2023010101），窗口宽度小于 860px 时隐藏品牌区并显示移动端标题。主布局与登录页效果如下图所示。")
add_image("frontend-login.png", "图 3-2 系统登录界面")
add_image("frontend-dashboard-admin.png", "图 3-3 管理员首页（角色动态菜单）")
para("各角色登录后菜单按路由 meta.roles 动态生成：管理员显示首页、成绩查询与审核、成绩统计、基础数据管理；教师显示首页、成绩录入；学生显示首页、我的成绩。")
caption("表 3-24 角色功能菜单")
add_table(
    ["角色", "侧边栏菜单", "默认首页"],
    [
        ["管理员 ADMIN", "首页 / 成绩查询与审核 / 成绩统计 / 基础数据管理", "/dashboard"],
        ["教师 TEACHER", "首页 / 成绩录入", "/dashboard"],
        ["学生 STUDENT", "首页 / 我的成绩", "/dashboard"],
    ],
    widths=[2.8, 8.2, 3.4],
    center_cols=[0, 2],
)

# ============================== 四 系统实现 ==============================
h1("四 系统实现")
h2("4.1 开发环境配置")
para("（1）数据库准备：安装 MySQL 8 后依次执行 sql/01_schema.sql 与 sql/02_data.sql 创建 grade_management 库、12 张表并导入测试数据。")
para("（2）后端配置：backend/src/main/resources/application.yml 中配置数据源（默认 localhost:3306/grade_management，可通过环境变量 DB_HOST、DB_PORT、DB_NAME、DB_USERNAME、DB_PASSWORD 覆盖）、JWT 密钥与过期时间（默认 24 小时）、跨域来源与 MyBatis-Plus 映射配置；执行 mvn -DskipTests package 打包后运行 java -jar target/grade-management-backend-1.0.0.jar，或在 IDEA 中运行 GradeManagementApplication。")
para("（3）前端配置：frontend/vite.config.js 中配置端口 5173、@ 路径别名以及 /api 到 http://localhost:8080 的开发代理；执行 pnpm install 安装依赖，pnpm dev 启动开发服务器，pnpm build 生成生产构建产物到 dist 目录。")
para("（4）Docker 部署：docker-compose.yml 编排 MySQL、后端、Nginx 前端三个服务，环境变量与端口可通过 .env 配置，具体部署步骤见第六章。")
para("项目主要配置文件如下：")
caption("表 4-1 主要配置文件说明")
add_table(
    ["文件", "说明"],
    [
        ["backend/pom.xml、backend/settings.xml", "Maven 依赖与构建配置；settings.xml 供 Docker 构建阶段使用阿里云公共镜像"],
        ["backend/src/main/resources/application.yml", "数据源、JWT、跨域、MyBatis-Plus 配置（支持环境变量覆盖）"],
        ["backend/src/main/resources/mapper/*.xml", "成绩管理关联查询与统计 SQL"],
        ["frontend/vite.config.js", "Vite 开发代理（/api → localhost:8080）、别名与构建配置"],
        ["frontend/nginx.conf", "Nginx 静态资源托管、History 回退、/api 反向代理"],
        ["docker-compose.yml、.env.example、backend/Dockerfile、frontend/Dockerfile", "Docker 部署编排、环境变量示例与镜像构建文件"],
    ],
    widths=[7.0, 7.2],
)
h2("4.2 主要功能模块实现")
h3("4.2.1 用户登录与权限控制模块")
para("登录接口 POST /api/auth/login 接收用户名与密码，后端通过 AuthenticationManager（DaoAuthenticationProvider）调用 UserDetailsServiceImpl 查询 sys_user，并使用 BCryptPasswordEncoder 比对密文；认证通过且账号启用后，使用 JJWT 生成 HS256 JWT（subject 为用户 ID，携带 username、realName、role 声明），并更新最后登录时间。")
para("请求认证由 JwtAuthenticationFilter 完成：解析 Authorization: Bearer <token>，校验签名与过期时间，并回查数据库确认用户 ID 一致且账号处于启用状态，再写入 SecurityContext。该设计使账号被禁用后旧令牌立即失效。")
para("权限控制采用 @EnableMethodSecurity + @PreAuthorize 注解实现角色隔离（如 hasRole('ADMIN')、hasRole('TEACHER')、hasRole('STUDENT')），并在业务层校验数据归属；未登录或令牌失效返回 401 JSON，角色不匹配返回 403 JSON。")
h3("4.2.2 教师成绩录入模块")
para("教师成绩录入页面首先调用 GET /api/teacher/teaching-classes 加载本人所授教学班（可按学期筛选），选择教学班后加载学生名单与已有成绩；表格中平时、期末成绩使用数字输入框（0~100，步长 0.5，保留 1 位小数），总评实时按 40%/60% 计算并展示；已审核通过（auditStatus = 2）的行锁定不可编辑。")
para("保存时仅提交有改动的行（dirty 行高亮），调用 POST /api/teacher/grades/save；提交审核前若有未保存修改会提示先保存，提交调用 POST /api/teacher/grades/submit，后端校验所有选课学生均已录入完整成绩并将草稿/已驳回记录置为待审核。")
para("教师还可点击“添加学生”将学生加入教学班：添加类型支持正常、重修、补考——选择重修会标记选课 is_retake=1 并生成备注为“重修”的成绩草稿，选择补考会生成备注为“补考”的成绩草稿。表格中“修读类型”（正常/重修）与“成绩备注”（补考、重修、缓考、缺考、作弊等，可自定义输入）均可直接修改并随“保存更改”提交；备注为“补考”时平时成绩输入框自动禁用并清空，只需填写补考（期末）成绩，总评等于该补考成绩；对未审核通过的学生可点击“移除”删除其选课与成绩草稿（已审核通过的学生不可移除）。")
code_block(
    "public static BigDecimal calcTotal(BigDecimal usualScore, BigDecimal finalScore) {\n"
    "    if (usualScore == null || finalScore == null) return null;\n"
    "    return usualScore.multiply(new BigDecimal(\"0.4\"))\n"
    "            .add(finalScore.multiply(new BigDecimal(\"0.6\")))\n"
    "            .setScale(2, RoundingMode.HALF_UP);\n"
    "}"
)
add_image("frontend-teacher-grade-entry.png", "图 4-1 教师成绩录入界面（T1001 张明华）")
h3("4.2.3 管理员成绩审核与统计模块")
para("管理员成绩审核页面支持按专业（学院—专业—班级联动）、班级、课程、学期、审核状态与学号/姓名关键字进行多条件筛选，调用 GET /api/admin/grades/page 分页展示；可勾选待审核行进行批量通过/驳回，也可在行内操作或打开详情弹窗查看完整信息后审核；驳回时必须填写审核意见；导出明细调用 GET /api/admin/grades/export 下载带 UTF-8 BOM 的 CSV 文件。")
para("成绩统计页面调用 GET /api/admin/grades/statistics 与导出接口，展示平均分、最高分、最低分、及格率、优秀率等 KPI 卡片、各分数段分布进度条以及按教学班统计表格。统计与导出仅统计审核通过（audit_status = 2）的成绩。")
add_image("frontend-admin-grade-manage.png", "图 4-2 管理员成绩查询与审核界面")
add_image("frontend-admin-statistics.png", "图 4-3 管理员成绩统计界面")
h3("4.2.4 学生成绩查询模块")
para("学生成绩查询页面调用 GET /api/student/grades/transcript、/gpa、/distribution 接口（身份取自 JWT 中的当前用户，不接受他人学生 ID 参数），展示总 GPA、学分加权平均分、已修学分、课程门次 KPI 卡片，各学期平均分/GPA 趋势折线图与成绩分布环形图（ECharts），以及成绩单明细表格；支持按学期筛选。")
para("GPA 采用 4.0 制并按学分加权：GPA = Σ(课程绩点 × 学分) / Σ学分；相同课程多次修读（重修）时按已通过成绩分别计入。绩点换算规则如下表。")
caption("表 4-2 百分制成绩与绩点换算（4.0 制）")
add_table(
    ["成绩区间（总评）", "绩点", "成绩区间（总评）", "绩点"],
    [
        ["90 ~ 100", "4.0", "72 ~ 74.99", "2.3"],
        ["85 ~ 89.99", "3.7", "68 ~ 71.99", "2.0"],
        ["82 ~ 84.99", "3.3", "64 ~ 67.99", "1.5"],
        ["78 ~ 81.99", "3.0", "60 ~ 63.99", "1.0"],
        ["75 ~ 77.99", "2.7", "60 以下", "0"],
    ],
    widths=[3.9, 3.6, 3.9, 3.6],
    center_cols=[0, 1, 2, 3],
)
add_image("frontend-student-grades.png", "图 4-4 学生成绩查询界面（王浩然，含 ECharts 图表）")
h3("4.2.5 基础数据管理模块")
para("基础数据管理页面采用 el-tabs 组织专业管理、班级管理、课程管理、用户管理四个 Tab（后三个懒加载），各子页面结构统一为：筛选表单 + 新增按钮、带分页表格、新增/编辑对话框、删除确认。下拉选项统一由 GET /api/admin/basic/options 加载，增删改后刷新选项。")
para("专业、班级、课程管理按编号/名称查询并支持新增、修改、删除；删除前检查引用关系（有班级的专业、有学生或被教学班占用的班级、已开设教学班的课程禁止删除），前端对删除失败给出提示；班级的班主任从教师列表选择，课程设置性质（必修/选修）、学分、学时与考核方式。")
para("用户管理支持按角色/状态/关键字查询；新增用户时按角色显示不同档案字段（教师：工号、学院、职称；学生：学号、班级、入学年份），初始密码默认 123456；支持编辑基本信息、重置密码、启用/禁用（不能禁用当前登录账号）。用户列表通过 UserVO 返回，不包含密码字段。")
add_image("frontend-admin-basic-data.png", "图 4-5 基础数据管理界面（专业管理 Tab）")

# ============================== 五 系统测试 ==============================
h1("五 系统测试")
h2("5.1 测试环境")
para("测试环境：Windows 11（64 位）；JDK 17.0.20；Maven 3.9.16；MySQL 8.0.41（宿主机）/ MySQL 8.0.46（Docker 容器）；Node.js 24.21.0 + pnpm 11.7.0；Docker Desktop 29.10.2（WSL 3.0.5、Compose v5.8.1）；浏览器为 Microsoft Edge（含无头模式用于页面渲染检查）。后端服务端口 8080（Docker 映射 18080），前端开发服务器端口 5173，Docker 前端端口 80。")
para("测试数据由 sql/02_data.sql 提供：36 个用户（1 管理员、5 教师、30 学生）、3 个专业、6 个班级、10 门课程、18 个教学班、175 条选课记录与 173 条成绩记录，覆盖草稿、待审核、已通过、已驳回、不及格重修、补考与未录入等业务状态（详见 3.3.2 节）。")
h2("5.2 功能测试用例及结果")
para("使用接口请求工具（curl）对认证授权、成绩管理、基础数据管理等接口进行了测试，主要测试用例如下表。")
caption("表 5-1 主要接口测试用例及结果")
add_table(
    ["编号", "测试内容 / 输入", "预期结果", "实际结果"],
    [
        ["T01", "admin / T1001 / 2023010101 使用密码 123456 登录", "200，返回 JWT 与对应角色", "通过"],
        ["T02", "错误密码、不存在的用户登录", "401，提示“用户名或密码错误”", "通过"],
        ["T03", "被禁用账号登录", "403，提示“账号已被禁用”", "通过"],
        ["T04", "不带 token 或非法 token 访问受保护接口", "401 统一 JSON", "通过"],
        ["T05", "管理员访问教师/学生接口、教师访问管理员接口、学生访问教师接口", "403 统一 JSON（角色不匹配）", "通过"],
        ["T06", "教师查询本人教学班与学生名单", "200，返回真实学生与成绩数据", "通过"],
        ["T07", "教师为 C语言程序设计（软工）缺失成绩的 2 名学生录入 86/74、90/81", "总评 78.80、84.60，状态为未提交（0）", "通过"],
        ["T08", "教师修改已审核通过的成绩", "400，提示“存在已审核通过的成绩，不能修改”", "通过"],
        ["T09", "教师录入平时成绩 101（超过范围）", "400，提示“平时成绩不能大于100”", "通过"],
        ["T10", "教师提交 C语言程序设计成绩审核", "2 条草稿 + 2 条已驳回 → 待审核，6 条已通过保持不变", "通过"],
        ["T11", "再次提交无草稿/驳回成绩的教学班", "400，提示“当前没有需要提交审核的成绩”", "通过"],
        ["T12", "管理员按专业+班级+课程+学期筛选分页查询", "返回正确条数与记录（如 2023 级计科2301 数据结构 5 条）", "通过"],
        ["T13", "管理员按关键字“陈梓涵”查询", "返回该生相关成绩记录", "通过"],
        ["T14", "管理员批量审核通过 4 条待审核成绩", "200，状态变为已通过并记录审核人/审核时间", "通过"],
        ["T15", "管理员驳回成绩（不填/填写意见）", "不填意见返回 400；填写意见成功置为已驳回", "通过"],
        ["T16", "管理员对已通过成绩再次审核", "400，提示只能审核待审核状态成绩", "通过"],
        ["T17", "管理员查询成绩统计（学期 1）", "110 条，平均 77.36、最高 93.60、最低 50.60、及格率 95.45%、优秀率 3.64%，按教学班 9 行", "通过"],
        ["T18", "导出成绩明细 CSV / 统计 CSV", "200，UTF-8 BOM，明细表头+110 行、统计表头+9 行", "通过"],
        ["T19", "学生王浩然查看成绩单、GPA、分布", "5 条已通过成绩；GPA 2.77、加权平均 77.39、学分 17；分布良好 1、中等 4", "通过"],
        ["T20", "基础数据：专业/班级/课程新增→修改→删除，重复编码、删除被引用数据", "操作成功；重复编码返回 400；存在引用时禁止删除并提示原因", "通过"],
        ["T21", "用户管理：新建学生/教师用户→登录→修改→重置密码→禁用", "登录成功；重置后密码 123456 可登录；禁用后登录 403；角色不合法或账号重复返回 400", "通过"],
        ["T22", "教师为 TC16 添加学生并选择“补考”，保存补考成绩 55（无平时成绩）", "200，生成备注“补考”的草稿，总评 = 55.00；补考缺期末或非补考缺平时均返回 400", "通过"],
        ["T23", "教师将该记录修改为“重修”（平时 80、期末 70、isRetake=1）", "总评 = 74.00，选课 is_retake=1，成绩备注变为“重修”", "通过"],
        ["T24", "修改已驳回成绩的备注为“缓考”、修读类型为重修，再改回原值", "保存成功且状态回到未提交，备注与修读类型修改生效", "通过"],
        ["T25", "提交 TC16 审核（含 1 条已通过 + 1 条补考无平时成绩 + 1 条重修草稿）", "补考与重修草稿置为待审核（1），已通过记录保持（2）", "通过"],
        ["T26", "管理员按成绩类型筛选（全部 / 补考 / 重修 / 正常）", "173 条 = 补考 3 + 重修 5 + 正常 165；各类型筛选结果正确", "通过"],
        ["T27", "移除学生：已审核通过返回 400；待审核的补考学生可移除；重复添加返回 400", "均符合预期", "通过"],
    ],
    widths=[1.1, 5.5, 4.9, 1.2],
    center_cols=[0, 3],
)
para("前端执行 pnpm build 构建成功；使用无头 Edge 渲染各页面并检查 DOM 内容，同时保存页面截图（见 docs/screenshots 与附录 3）。前端页面测试结果如下表。")
caption("表 5-2 前端页面测试用例及结果")
add_table(
    ["页面", "验证内容", "结果"],
    [
        ["登录页", "页面渲染、欢迎登录文案、演示账号按钮、表单校验", "通过"],
        ["管理员首页", "侧边栏仅显示管理员菜单（首页/成绩查询与审核/成绩统计/基础数据管理）、用户信息/角色标签、面包屑", "通过"],
        ["教师成绩录入页", "加载本人教学班列表、学生名单表格、40%/60% 总评提示、保存与提交按钮、状态标签", "通过"],
        ["管理员审核页", "多条件筛选下拉、共 173 条分页、表格显示学号/姓名/课程/平时/期末/总评/状态、批量通过/驳回/详情、导出", "通过"],
        ["成绩统计页", "KPI 卡片、分数段分布进度条、按教学班统计表、导出统计按钮", "通过"],
        ["基础数据管理页", "专业/班级/课程/用户四个 Tab，专业表格显示 3 个专业及所属学院，新增专业按钮", "通过"],
        ["学生成绩页", "KPI 卡片、2 个 ECharts canvas（趋势折线图 + 分布环形图）、成绩单表格", "通过"],
        ["路由守卫", "未登录访问 /teacher/grades 跳转登录页；教师访问 /admin/grades 跳转 403；未知路径显示 404", "通过"],
    ],
    widths=[2.4, 10.8, 1.2],
    center_cols=[0, 2],
)
para("数据一致性与安全性检查结果如下（SQL 校验与 BCrypt 逐一校验）：")
caption("表 5-3 数据一致性与安全性检查")
add_table(
    ["检查项", "检查方法", "结果"],
    [
        ["总评公式一致性", "SQL 校验：ABS(total_score - ROUND(usual_score*0.4 + final_score*0.6, 2)) > 0.001", "0 条不匹配"],
        ["选课与成绩关系", "选课左连接成绩：无成绩的选课 2 条（即未录入场景）；成绩无对应选课 0 条", "符合预期"],
        ["审核字段一致性", "已通过必有审核人与审核时间、待审核/草稿无审核人、驳回必有审核意见", "全部符合"],
        ["录入教师/审核人角色", "录入教师均为 TEACHER 角色，审核人均为 ADMIN 角色", "0 条异常"],
        ["密码加密", "从数据库取出 36 个 BCrypt 密文逐一用 bcrypt 校验明文 123456", "36/36 通过，且盐值互不相同"],
        ["密码泄露检查", "用户列表/登录响应/当前用户信息不包含密码字段", "通过"],
        ["统计数据口径", "学生端成绩单、GPA、分布与管理员统计仅统计审核通过（audit_status = 2）的成绩", "通过"],
    ],
    widths=[3.2, 8.4, 2.6],
    center_cols=[0, 2],
)
h2("5.3 性能与兼容性测试")
para("在 Windows 11 的 Docker 部署环境中，通过 Nginx（http://localhost/api）对主要接口进行计时测试（curl 记录 time_total，取一次实测值；首次请求包含冷启动影响）：")
caption("表 5-4 主要接口响应时间实测（Docker + Nginx）")
add_table(
    ["接口", "请求说明", "响应时间", "响应大小"],
    [
        ["POST /api/auth/login", "管理员登录（BCrypt 校验 + 签发 JWT）", "约 509 ms", "—"],
        ["GET /api/admin/grades/page", "pageNum=1&pageSize=10", "约 166 ms", "8146 字节"],
        ["GET /api/admin/grades/statistics", "全部已通过成绩统计（148 条）", "约 30 ms", "7510 字节"],
        ["GET /api/admin/basic/options", "学院/专业/班级/教师选项", "约 33 ms", "1622 字节"],
        ["GET /api/admin/grades/export", "导出成绩明细 CSV（173 条）", "约 51 ms", "51786 字节"],
    ],
    widths=[4.6, 5.0, 2.2, 2.4],
    center_cols=[0, 2, 3],
)
para("说明：接口响应时间在容器环境受主机负载影响；登录接口主要耗时在 BCrypt 校验，后续请求毫秒级返回。前端生产构建 pnpm build 耗时约 1 秒，Docker 镜像大小约：后端 502MB、前端 104MB、MySQL 8.0 基础镜像 1.1GB。")
para("兼容性测试：在 Microsoft Edge（Chromium 内核，1440×900 窗口及无头模式）下对登录页、首页、教师录入页、管理员审核/统计/基础数据页、学生成绩页进行渲染与 DOM 检查，页面布局与图表显示正常；界面采用响应式设计（宽度 <992px 侧边栏自动折叠、<860px 登录页隐藏品牌区），可适配不同分辨率的 PC 浏览器；后端在 JDK 17 与 Docker 容器内运行一致，MySQL 8.0.41 与容器内 8.0.46 均通过全部测试。")

# ============================== 六 部署与运行说明 ==============================
h1("六 部署与运行说明")
h2("6.1 部署步骤")
para("项目提供基于 Docker Compose 的一键部署方案（MySQL 8 + Spring Boot 后端 + Nginx 前端），已在 Windows 11 + Docker Desktop 29.10.2（WSL 3.0.5、Compose v5.8.1）环境中实际部署验证。部署文件如下：")
caption("表 6-1 部署文件清单")
add_table(
    ["文件", "说明"],
    [
        ["backend/Dockerfile", "后端多阶段构建：maven:3.9-eclipse-temurin-17 构建 → eclipse-temurin:17-jre 运行，内置 curl 健康检查"],
        ["backend/settings.xml", "Docker 构建阶段使用的 Maven 配置（阿里云公共镜像，加速依赖下载）"],
        ["frontend/Dockerfile", "前端多阶段构建：node:24-alpine + pnpm 11 构建 → nginx:stable-alpine 托管 dist"],
        ["frontend/nginx.conf", "SPA History 路由回退（try_files $uri $uri/ /index.html）、/api 反向代理到 backend:8080、静态资源缓存与 Gzip"],
        ["docker-compose.yml", "编排 mysql、backend、frontend 三个服务，配置网络、数据卷、环境变量与健康检查"],
        [".env.example", "环境变量示例（数据库密码、JWT 密钥、端口等）"],
        ["sql/01_schema.sql、sql/02_data.sql", "挂载到 MySQL 初始化目录，首次启动自动建表并导入测试数据"],
        ["docs/DOCKER_DEPLOY.md", "部署指南：架构、启动命令、访问方式、运维命令与常见问题"],
    ],
    widths=[4.6, 9.6],
)
para("部署步骤如下（在项目根目录执行，PowerShell）：")
code_block(
    "Copy-Item .env.example .env           # 可选：修改数据库密码、JWT 密钥与端口\n"
    "docker compose up -d --build          # 构建镜像并后台启动全部服务\n"
    "docker compose ps                     # 查看三个服务状态（等待 healthy）\n"
    "docker compose logs -f backend        # 查看后端日志\n"
    "docker compose down                   # 停止并删除容器（保留 MySQL 数据卷）\n"
    "docker compose down -v                # 同时删除数据卷（下次启动重新导入 SQL）"
)
para("编排服务与端口：mysql 容器 3306（宿主机 13306，MYSQL_HOST_PORT）、backend 容器 8080（宿主机 18080，BACKEND_PORT）、frontend 容器 80（宿主机 80，WEB_PORT）。MySQL 首次初始化（数据卷为空）会自动按文件名顺序执行 sql/01_schema.sql 与 sql/02_data.sql；数据卷为 grade_management_mysql_data，容器网络为 grade_management_net。compose 依赖顺序为 mysql（healthy）→ backend（/api/health 健康检查通过）→ frontend。")
para("实际部署验证结果：三个容器（grade-management-mysql-1、grade-management-backend-1、grade-management-frontend-1）均处于 healthy 状态；经 Nginx 访问 http://localhost/api/health 返回 UP；使用 admin / 123456 登录成功并查询到 173 条成绩分页数据；SPA History 路由 /teacher/grades 正常回退到 index.html；MySQL 容器内已自动导入 36 个用户、30 名学生、173 条成绩（已通过 148 条）。部署后的登录页面如下图所示。")
add_image("docker-login.png", "图 6-1 Docker 部署后通过 http://localhost 访问的登录界面")
para("本地开发方式（不使用 Docker）同样可用：在 MySQL 中导入两个 SQL 脚本后，backend 目录下执行 mvn -DskipTests package 与 java -jar target/grade-management-backend-1.0.0.jar；frontend 目录下执行 pnpm install 与 pnpm dev；访问 http://localhost:5173（Vite 将 /api 代理到 http://localhost:8080）。")
h2("6.2 系统运行环境要求与访问方式")
para("（1）运行环境要求：Docker 部署需安装 Docker Desktop（Windows/macOS）或 Docker Engine + Compose V2（Linux），建议分配 4GB 以上内存；默认使用宿主机 80（前端）、18080（后端）、13306（MySQL）端口，若被占用可通过 .env 中 WEB_PORT、BACKEND_PORT、MYSQL_HOST_PORT 修改；浏览器使用 Chrome/Edge/Firefox 等现代浏览器。")
para("（2）访问方式：Docker 部署后浏览器访问 http://localhost（默认 80 端口，如修改 WEB_PORT 则访问 http://localhost:端口）；后端健康检查 http://localhost:18080/api/health；MySQL 可通过 localhost:13306 连接（业务账号 grade_app / GradeApp@2026，root 密码 GradeRoot@2026，演示用）。本地开发方式访问 http://localhost:5173。")
para("（3）演示账号：管理员 admin、教师 T1001（张明华）/ T1002（李静）/ T1003（赵晓梅）/ T1004（王雅琪）/ T1005（陈立新）、学生 2023010101（王浩然）~ 2023030205，密码均为 123456。")
para("（4）环境变量（可通过 .env 覆盖）：MYSQL_ROOT_PASSWORD（默认 GradeRoot@2026）、MYSQL_DATABASE（grade_management）、DB_USERNAME（grade_app）、DB_PASSWORD（GradeApp@2026）、JWT_SECRET（默认演示密钥，生产环境务必修改）、JAVA_OPTS、WEB_PORT（80）、BACKEND_PORT（18080）、MYSQL_HOST_PORT（13306）。")
para("（5）常见问题：80 端口被占用可修改 WEB_PORT；首次启动 MySQL 初始化约需 20~60 秒，需等待 mysql 为 healthy 后后端才启动；Docker Hub 拉取慢可在 Docker Desktop 配置 registry-mirrors（本机已配置 daocloud、1ms、1panel、xuanyuan）；如修改了 SQL 需执行 docker compose down -v 后重新初始化；后端构建使用 backend/settings.xml 中的阿里云 Maven 镜像加速依赖下载。")

# ============================== 七 总结与展望 ==============================
h1("七 总结与展望")
h2("7.1 项目总结")
para(
    "本课程设计完成了大学成绩管理系统的需求分析、系统设计、数据库设计、后端实现、前端实现、测试与部署。"
    "系统实现了管理员、教师、学生三类角色的完整业务闭环：管理员维护专业/班级/课程/用户等基础数据，查询、审核并统计导出成绩；"
    "教师录入并提交本人教学班的成绩；学生查询个人成绩单、GPA 与成绩分布。"
    "系统使用 JWT + Spring Security 实现无状态认证与 RBAC 权限控制，使用 MyBatis-Plus 与多表关联 XML 实现灵活的成绩查询与统计，"
    "使用 Vue 3 + Element Plus + ECharts 实现响应式界面与图表展示；提供 Docker Compose 部署方案并已在 Docker 环境中实际运行验证，"
    "项目源代码已上传至 GitHub（https://github.com/05czx/grade-management-system）。"
)
h2("7.2 遇到的问题及解决方法")
para("开发与部署过程中遇到的主要问题及解决方法如下表所示。")
caption("表 7-1 遇到的问题及解决方法")
add_table(
    ["序号", "问题", "原因分析与解决方法"],
    [
        ["1", "IDEA 提示“Lombok requires enabled annotation processing”", "IDEA 未开启注解处理；点击通知“Enable annotation processing”或在 Settings → Compiler → Annotation Processors 中勾选启用，并在 pom.xml 的 maven-compiler-plugin 中显式配置 Lombok annotationProcessorPaths"],
        ["2", "IDEA 启动后端报 APPLICATION FAILED TO START", "8080 端口被命令行启动的后端或独立的 Tomcat 10.1.57 进程占用；通过端口监听排查并停止冲突进程（或在 .env/配置中调整端口），之后启动成功"],
        ["3", "Docker Hub 拉取镜像超时", "直连 registry-1.docker.io 失败；在 %USERPROFILE%\\.docker\\daemon.json 配置国内镜像加速（daocloud、1ms、1panel、xuanyuan）后拉取成功"],
        ["4", "Docker 构建后端时 Maven 下载依赖卡住", "容器内访问 Maven Central 较慢；新增 backend/settings.xml 使用阿里云公共镜像，并在 Dockerfile 构建阶段使用 -s settings.xml，同时去掉耗时较长的 dependency:go-offline"],
        ["5", "GitHub 无法访问 / 无法推送", "本机 DNS 将 github.com 解析到错误 IP；在 hosts 中添加 20.205.243.166 github.com 映射并刷新 DNS，通过 GitHub 设备授权流程登录后创建仓库并推送"],
        ["6", "PowerShell 中内联 JSON 参数调用 curl 报 400 请求体格式错误", "PowerShell 对引号的转义与预期不一致；将请求体写入临时文件并使用 curl --data-binary @file 提交"],
        ["7", "MyBatis-Plus 启动警告“Can not find table primary key in Class: TeachingClassClass”", "teaching_class_class 表为联合主键，实体无单一 @TableId；属预期警告，不影响功能，Mapper 中使用自定义条件操作该表"],
        ["8", "Hibernate Validator 警告 @Valid 用于 List 容器已废弃", "将 GradeSaveRequest 中 List<Grade> 改为 List<@Valid GradeItem>，消除警告"],
        ["9", "禁用用户后旧 JWT 仍可访问", "在 JwtAuthenticationFilter 中解析令牌后回查数据库，校验用户 ID 一致且账号启用，禁用账号的旧令牌立即返回 401"],
    ],
    widths=[1.0, 5.0, 8.0],
    center_cols=[0],
)
h2("7.3 系统不足与改进方向")
for t in [
    "Docker 部署已在 Windows 11 + Docker Desktop（WSL2）环境中实际运行验证；如需在 Linux 服务器或生产环境部署，可进一步调整资源限制、日志与镜像加速配置；",
    "教学班管理、选课管理、学期管理、学院管理目前以数据库表与测试数据形式存在，尚未提供对应的管理页面，后续可补充开课、选课等模块；",
    "成绩修改与审核过程可增加独立的操作日志表，以支持更完整的审计追溯；",
    "可引入 Excel 模板导入/导出与批量成绩校验，提高教务人员使用效率；",
    "可补充单元测试与自动化接口测试覆盖率，针对并发提交、成绩修改等场景增加乐观锁或事务控制；",
    "生产环境需进一步完善 HTTPS、密钥管理、数据库备份与日志监控等措施。",
]:
    bullet(t)

# ============================== 附录（可选） ==============================
h1("附录（可选）")
h2_large("附录1：主要源代码目录结构")
code_block(
    "javaweb课程设计/\n"
    "├── backend/                    # Spring Boot 4 后端（Maven 项目）\n"
    "│   ├── pom.xml  Dockerfile  settings.xml  .dockerignore\n"
    "│   └── src/main/java/com/university/grade/\n"
    "│       ├── GradeManagementApplication.java\n"
    "│       ├── controller/         # 7 个 REST 控制器\n"
    "│       ├── service/  service/impl/  # 5 个业务接口及实现\n"
    "│       ├── mapper/  entity/    # 12 个 Mapper / 实体类\n"
    "│       ├── dto/  vo/           # 请求参数与视图对象\n"
    "│       ├── config/  security/  # 安全、跨域、JWT 等配置\n"
    "│       ├── utils/  common/     # 工具类、统一响应与异常处理\n"
    "│   └── src/main/resources/     # application.yml、mapper/*.xml\n"
    "├── frontend/                   # Vue 3 前端（Vite 项目）\n"
    "│   ├── package.json  vite.config.js  Dockerfile  nginx.conf\n"
    "│   └── src/  main.js  App.vue  api/  layout/  router/  stores/\n"
    "│       └── views/  login/  dashboard/  teacher/  admin/  student/\n"
    "├── sql/                        # 01_schema.sql、02_data.sql\n"
    "├── docs/                       # DOCKER_DEPLOY.md、screenshots/\n"
    "├── docker-compose.yml  .env.example  .gitignore  README.md\n"
    "└── 提交材料/                   # 设计报告、AI 对话记录、源码压缩包",
    size=8.0,
)


def sql_excerpt(table_names):
    out_lines = []
    for tname in table_names:
        m = re.search(rf"CREATE TABLE {tname} \(.*?\n\) ENGINE=.*?;", SCHEMA_TEXT, re.S)
        if not m:
            continue
        for line in m.group(0).split("\n"):
            s = line.strip()
            if not s:
                continue
            s = re.sub(r"\s{2,}", " ", s)
            out_lines.append(s)
        out_lines.append("")
    return "\n".join(out_lines)


h2_large("附录2：数据库建表SQL脚本")
para("完整的建表脚本为 sql/01_schema.sql（共 12 张表），测试数据脚本为 sql/02_data.sql。下面列出核心表的建表 SQL 作为示例（sys_user、teaching_class、teaching_class_class、enrollment、grade）：", indent=True)
code_block(sql_excerpt(["sys_user", "teaching_class", "teaching_class_class", "enrollment", "grade"]), size=7.5)

h2_large("附录3：系统运行截图")
para("系统主要运行界面截图如下（更多截图保存在 docs/screenshots 目录）：")
SHOT_ITEMS = [
    ("frontend-login.png", "登录页面"),
    ("frontend-dashboard-admin.png", "管理员首页（角色动态菜单）"),
    ("frontend-teacher-grade-entry.png", "教师成绩录入页面"),
    ("frontend-admin-grade-manage.png", "管理员成绩查询与审核页面"),
    ("frontend-admin-statistics.png", "管理员成绩统计页面"),
    ("frontend-student-grades.png", "学生成绩查询页面（ECharts）"),
    ("frontend-admin-basic-data.png", "基础数据管理页面"),
    ("docker-login.png", "Docker 部署后登录页面（http://localhost）"),
]
grid = doc.add_table(rows=4, cols=2)
grid.alignment = WD_TABLE_ALIGNMENT.CENTER
grid.autofit = False
for idx, (fname, cap) in enumerate(SHOT_ITEMS):
    cell = grid.cell(idx // 2, idx % 2)
    cell.width = Cm(7.1)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(SHOTS, fname), width=Cm(6.6))
    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(6)
    p2.paragraph_format.line_spacing = 1.0
    r = p2.add_run(cap)
    set_run_font(r, size=9)
for ci in range(2):
    grid.columns[ci].width = Cm(7.1)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes")
headings_out = os.environ.get("HEADINGS_OUT")
if headings_out:
    with open(headings_out, "w", encoding="utf-8") as f:
        json.dump(HEADINGS, f, ensure_ascii=False, indent=1)
    print("headings written:", headings_out, len(HEADINGS))
