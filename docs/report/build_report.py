# -*- coding: utf-8 -*-
"""生成《大学成绩管理系统》课程设计报告（Word 文档）。"""
import json
import os
import re

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = r"C:\Users\lenovo\Desktop\javaweb课程设计"
SHOTS = os.path.join(ROOT, "docs", "screenshots")
OUT = os.path.join(ROOT, "提交材料", "大学成绩管理系统-设计报告.docx")
SCHEMA = os.path.join(ROOT, "sql", "01_schema.sql")

TOC_DATA = None
if os.environ.get("TOC_DATA") and os.path.exists(os.environ["TOC_DATA"]):
    with open(os.environ["TOC_DATA"], encoding="utf-8") as f:
        TOC_DATA = json.load(f)
HEADINGS = []

CN_BODY = "宋体"
CN_HEAD = "黑体"
EN = "Times New Roman"
MONO = "Consolas"

doc = Document()

# ----------------------------- 基础样式 -----------------------------
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.5)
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


normal = doc.styles["Normal"]
set_style_font(normal, CN_BODY, EN, 12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(3)

HEADING_SIZES = {1: 16, 2: 14, 3: 12}
for lvl, sz in HEADING_SIZES.items():
    st = doc.styles[f"Heading {lvl}"]
    set_style_font(st, CN_HEAD, "Arial", sz, bold=True, color=(0, 0, 0))
    st.paragraph_format.space_before = Pt(14 if lvl == 1 else 9)
    st.paragraph_format.space_after = Pt(8 if lvl == 1 else 5)
    st.paragraph_format.line_spacing = 1.25
    st.paragraph_format.keep_with_next = True
    if lvl == 1:
        st.paragraph_format.page_break_before = True


# ----------------------------- 段落 / 表格 / 图片辅助 -----------------------------
def para(text="", indent=True, bold=False, size=12, align=None, cn=CN_BODY, en=EN,
         before=0, after=4, line=1.5, color=None, italic=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "justify":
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
    pf.line_spacing = 1.5
    pf.space_after = Pt(2)
    r = p.add_run("● " + text)
    set_run_font(r, size=size)
    return p


def h1(text):
    doc.add_paragraph(text, style="Heading 1")
    HEADINGS.append({"level": 1, "title": text})


def h2(text):
    doc.add_paragraph(text, style="Heading 2")
    HEADINGS.append({"level": 2, "title": text})


def h3(text):
    doc.add_paragraph(text, style="Heading 3")
    HEADINGS.append({"level": 3, "title": text})


def add_field(paragraph, instr, size=9, placeholder="1"):
    def mk_run():
        r = paragraph.add_run()
        set_run_font(r, size=size)
        return r._r

    r = mk_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r.append(fc)
    r = mk_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r.append(it)
    r = mk_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r.append(fc)
    r = mk_run()
    t = OxmlElement("w:t")
    t.text = placeholder
    r.append(t)
    r = mk_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r.append(fc)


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
    """写入目录：目录条目作为 TOC 域的缓存结果，Word 打开时可按域自动重新生成。"""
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
        pf.line_spacing = 1.12
        pf.space_after = Pt(0)
        pf.left_indent = Cm({1: 0.0, 2: 0.55, 3: 1.1}[lvl])
        if lvl == 1:
            pf.space_before = Pt(4)
        pf.tab_stops.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        size = {1: 11.5, 2: 10.5, 3: 10.0}[lvl]
        r = p.add_run(title)
        set_run_font(r, cn=CN_HEAD if lvl == 1 else CN_BODY, en=EN, size=size, bold=(lvl == 1))
        r2 = p.add_run("\t" + str(pg))
        set_run_font(r2, size=size)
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
    p = para(text, indent=False, bold=True, size=10.5, align="center", before=5, after=4, cn=CN_HEAD, en="Arial")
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
            if i in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run_font(r, size=font_size)
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if widths:
        for i, w in enumerate(widths):
            table.columns[i].width = Cm(w)
            for cell in table.columns[i].cells:
                cell.width = Cm(w)
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    return table


def add_image(filename, cap, width=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(SHOTS, filename), width=Cm(width))
    caption(cap)


def code_block(code, size=8.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.4)
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.0
    shade_paragraph(p, "F2F2F2")
    lines = code.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        r = p.add_run(line)
        set_run_font(r, cn=CN_BODY, en=MONO, size=size)
        if idx < len(lines) - 1:
            r.add_break()


# 页眉页脚：首页（封面）不显示，其余页显示
sec.different_first_page_header_footer = True
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hr = hp.add_run("大学成绩管理系统课程设计报告")
set_run_font(hr, size=9, color=(0x80, 0x80, 0x80))
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = fp.add_run("第 ")
set_run_font(r1, size=9)
add_field(fp, "PAGE", size=9)
r2 = fp.add_run(" 页")
set_run_font(r2, size=9)

# 打开文档时更新域（目录页码）
settings = doc.settings.element
update_fields = OxmlElement("w:updateFields")
update_fields.set(qn("w:val"), "true")
settings.append(update_fields)

# ============================== 封面 ==============================
para("", indent=False, after=0)
para("", indent=False, after=0)
para("", indent=False, after=0)
para("JavaWeb 课程设计报告", indent=False, align="center", size=18, bold=True, cn=CN_HEAD, en="Arial", after=24)
para("大学成绩管理系统", indent=False, align="center", size=30, bold=True, cn=CN_HEAD, en="Arial", after=12)
para("—— 基于 Spring Boot 4 + Vue 3 的成绩管理平台 ——", indent=False, align="center", size=14, after=40)
for label in ("学　　院", "专业班级", "学生姓名", "学　　号", "指导教师"):
    para(f"{label}：____________________", indent=False, align="center", size=14, after=12)
para("完成日期：2026 年 12 月", indent=False, align="center", size=14, after=60)
para("技术栈：Spring Boot 4 · MyBatis-Plus · MySQL 8 · Spring Security + JWT",
     indent=False, align="center", size=10.5, after=2, color=(0x60, 0x60, 0x60))
para("Vue 3 · Vite · Element Plus · Pinia · Vue Router · ECharts · Docker",
     indent=False, align="center", size=10.5, after=0, color=(0x60, 0x60, 0x60))
doc.add_page_break()

# ============================== 摘要 ==============================
para("摘  要", indent=False, align="center", size=18, bold=True, cn=CN_HEAD, en="Arial", after=14)
para(
    "本课程设计面向高校成绩管理业务，设计并实现了一套基于前后端分离架构的大学成绩管理系统。"
    "系统后端采用 Spring Boot 4、MyBatis-Plus 与 Spring Security，通过 JWT 实现无状态登录，"
    "并基于角色（管理员、教师、学生）进行方法级权限控制与数据归属校验；前端采用 Vue 3（Composition API）、"
    "Vite、Vue Router、Pinia、Element Plus 与 ECharts，实现响应式布局、角色动态菜单与数据可视化；"
    "数据库采用 MySQL 8.0，共设计 12 张表，覆盖用户、学院、专业、班级、教师、学生、学期、课程、"
    "教学班、教学班授课对象、选课与成绩等业务数据。系统实现了基础数据管理、教师成绩录入与提交审核、"
    "管理员多条件分页查询、成绩审核、统计分析及 CSV 导出、学生个人成绩单、GPA 计算与成绩分布等核心功能，"
    "并提供基于 Docker Compose（MySQL + 后端 + Nginx 前端）的一键部署方案。"
    "测试数据包含 4 个学院、3 个专业、6 个班级、5 名教师、30 名学生、10 门课程、18 个教学班、"
    "175 条选课记录和 173 条成绩记录，覆盖未提交、待审核、已通过、已驳回以及不及格、补考、重修等业务状态。"
    "经接口测试与浏览器页面测试，系统运行稳定，达到了课程设计目标。"
)
para("关键词：成绩管理；Spring Boot；Vue 3；JWT；RBAC；Docker", indent=False, bold=True, before=10, after=0)
doc.add_page_break()

# ============================== 目录 ==============================
para("目  录", indent=False, align="center", size=18, bold=True, cn=CN_HEAD, en="Arial", after=14)
render_toc()

# ============================== 第1章 绪论 ==============================
h1("第1章 绪论")
h2("1.1 设计背景与意义")
para(
    "高校成绩管理涉及管理员、教师、学生等多个角色，以及学院、专业、班级、学期、课程、教学班等多层组织与业务数据，"
    "具有数据量大、业务流程环环相扣、权限要求严格等特点。传统依靠纸质表格或 Excel 管理的方式容易出现成绩录入错误、"
    "审核流转不及时、查询统计困难、历史学期数据难以留存等问题。开发一套适合高校教学场景的成绩管理系统，"
    "将成绩的录入、审核、查询、统计与基础数据维护统一到信息系统中，可以提高教务工作效率、保证成绩数据的准确性与可追溯性。"
)
para(
    "本课题以“大学成绩管理系统”为题，按照课程设计任务书要求，使用 Spring Boot 4 与 Vue 3 完成前后端分离系统的设计与实现，"
    "并补充数据库脚本、测试数据以及 Docker 部署方案，力求覆盖成绩管理核心业务的全流程。"
)
h2("1.2 设计目标")
for t in [
    "实现管理员、教师、学生三类角色的登录认证与基于角色的访问控制（RBAC），保证数据安全；",
    "建立符合高校实际业务的数据库结构（多学院、多专业、多班级、多课程、多学期）；",
    "实现教师端成绩录入、自动计算总评（平时 40% + 期末 60%）、保存草稿与提交审核；",
    "实现管理员端按专业/班级/课程/学期等多条件分页查询、成绩审核（通过/驳回）、成绩统计与导出；",
    "实现学生端个人成绩单、GPA 计算、成绩分布与趋势图表；",
    "实现专业、班级、课程、用户等基础数据管理；",
    "提供响应式的前端界面与现代化的交互设计（侧边栏折叠、面包屑、用户信息等）；",
    "提供 Docker Compose 部署方案，便于演示与交付；",
    "将项目源代码托管至 GitHub 进行展示（https://github.com/05czx/grade-management-system）。",
]:
    bullet(t)
h2("1.3 开发环境与技术栈")
para("本系统采用前后端分离架构。后端使用 Java 17 与 Spring Boot 4 开发，前端使用 Vue 3 与 Vite 构建，数据库为 MySQL 8.0。主要技术栈如下表所示。")
caption("表 1-1 开发环境与技术栈")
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
        ["部署", "Docker / Compose / Nginx", "8.0 / stable-alpine", "容器化部署与反向代理"],
    ],
    widths=[2.4, 3.6, 3.4, 6.0],
    center_cols=[0, 1, 2],
)

# ============================== 第2章 需求分析 ==============================
h1("第2章 需求分析")
h2("2.1 用户角色与权限")
para("系统包含管理员（ADMIN）、教师（TEACHER）、学生（STUDENT）三类角色。不同角色登录后进入不同的功能菜单，后端接口同样按角色进行方法级权限校验。")
caption("表 2-1 系统角色及职责")
add_table(
    ["角色", "主要职责", "系统权限范围"],
    [
        ["管理员", "维护基础数据、查询审核成绩、统计分析", "基础数据（专业/班级/课程/用户）管理；成绩多条件查询、批量审核、统计与导出；查看全部成绩数据"],
        ["教师", "录入并提交本人授课教学班的成绩", "查询本人所授教学班与学生名单；录入/修改平时、期末成绩（自动计算总评）；提交审核"],
        ["学生", "查询本人成绩与学业情况", "查看本人各学期成绩单；查看 GPA 与成绩分布/趋势图表；仅能访问审核通过的成绩"],
    ],
    widths=[2.2, 5.4, 8.0],
    center_cols=[0],
)
h2("2.2 功能需求")
h3("2.2.1 管理员端")
for t in [
    "登录与获取当前用户信息；",
    "基础数据管理：学院/专业/班级/课程/用户等数据的分页查询与维护（新增、修改、删除、启停、重置密码等）；",
    "成绩多条件分页查询：按专业、班级、课程、学期、教学班、审核状态以及学号/姓名关键字筛选；",
    "成绩审核：对待审核成绩进行单条或批量“通过 / 驳回”，驳回时必须填写意见；",
    "成绩统计：平均分、最高分、最低分、及格率、优秀率、分数段分布、按教学班汇总；",
    "成绩导出：导出当前筛选条件下的成绩明细与统计报表（CSV，可用 Excel 打开）。",
]:
    bullet(t)
h3("2.2.2 教师端")
for t in [
    "查询本人所授教学班列表（含选课人数、成绩审核进度）；",
    "查看教学班学生名单（学号、姓名、班级、重修标记）及已有成绩；",
    "批量录入/修改平时与期末成绩，输入后实时计算总评（平时 40% + 期末 60%）；",
    "保存为草稿（未提交）；已审核通过的成绩不可修改；待审核成绩修改后回到草稿状态；",
    "提交审核：要求所有选课学生均已录入完整成绩，草稿/已驳回记录进入待审核状态。",
]:
    bullet(t)
h3("2.2.3 学生端")
for t in [
    "查看个人各学期成绩单（仅展示审核通过的课程成绩，可按学期筛选）；",
    "GPA 计算：4.0 制绩点、按学分加权，展示总 GPA 与各学期 GPA；",
    "成绩分布：优秀/良好/中等/及格/不及格各分数段统计与占比；",
    "成绩趋势图：各学期平均分与 GPA 变化趋势。",
]:
    bullet(t)
h2("2.3 核心业务流程")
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
    widths=[1.8, 3.2, 10.6],
    center_cols=[0, 1],
)
para(
    "成绩总评成绩按“平时成绩 × 40% + 期末成绩 × 60%”计算，四舍五入保留两位小数；平时、期末成绩取值范围均为 0~100。"
    "教师提交审核前，系统校验教学班所有在选学生均已录入平时、期末成绩；审核通过后成绩被锁定，学生端成绩单与 GPA 等统计仅基于审核通过（audit_status = 2）的成绩。"
)
h2("2.4 非功能需求")
for t in [
    "安全性：密码使用 BCrypt 加密存储；JWT 无状态认证；方法级权限控制；接口层面的角色与数据归属校验（教师只能操作本人教学班，学生只能查询本人数据）；",
    "易用性：界面采用现代 Web 设计，支持侧边栏折叠、面包屑导航、顶部用户信息、响应式布局，适配主流 PC 屏幕；",
    "可维护性：后端分层清晰（controller / service / mapper / entity / dto / vo / config / security / utils / common），前端按页面、接口、状态管理划分模块；",
    "一致性：数据库通过外键、唯一约束、CHECK 约束保证数据完整性；成绩录入自动计算总评；测试数据与业务状态一致；",
    "可部署性：提供 Dockerfile、docker-compose.yml 与 Nginx 配置，一键部署 MySQL、后端与前端三个服务。",
]:
    bullet(t)

# ============================== 第3章 系统总体设计 ==============================
h1("第3章 系统总体设计")
h2("3.1 系统总体架构")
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
    widths=[1.9, 6.4, 7.3],
    center_cols=[0],
)
h2("3.2 后端分层结构")
para("后端按标准分层组织，包结构如下表所示。")
caption("表 3-2 后端包结构说明")
add_table(
    ["包路径", "职责说明"],
    [
        ["com.university.grade.controller", "REST 控制器：AuthController、TeacherGradeController、AdminGradeController、StudentGradeController、AdminBasicController、HealthController 等"],
        ["com.university.grade.service / service.impl", "业务接口与实现：认证、教师端成绩、管理员端成绩、学生端成绩、基础数据管理"],
        ["com.university.grade.mapper", "MyBatis-Plus Mapper 接口（12 个实体的 BaseMapper）及关联查询方法"],
        ["com.university.grade.entity", "与 12 张数据表对应的实体类（MyBatis-Plus 注解映射）"],
        ["com.university.grade.dto / vo", "请求参数对象（登录、成绩保存、审核、查询等）与响应视图对象"],
        ["com.university.grade.config", "Spring Security、跨域、MyBatis-Plus、JWT 属性等配置类"],
        ["com.university.grade.security", "LoginUser（UserDetails）、UserDetailsServiceImpl、JwtAuthenticationFilter"],
        ["com.university.grade.utils", "JwtUtils、GradeUtils（总评/绩点/分布计算）"],
        ["com.university.grade.common", "统一响应 Result、分页 PageResult、业务异常与全局异常处理器"],
        ["src/main/resources/mapper", "MyBatis XML：多表关联查询、分页查询、统计 SQL"],
    ],
    widths=[6.4, 9.2],
)
h2("3.3 前端结构")
caption("表 3-3 前端目录结构说明")
add_table(
    ["目录 / 文件", "职责说明"],
    [
        ["src/main.js、App.vue", "应用入口：注册 Pinia、Router、Element Plus（中文语言包）与全局图标"],
        ["src/router/index.js", "路由表、菜单路由（meta.roles 控制角色可见性）、全局前置守卫与页面标题"],
        ["src/stores/user.js", "Pinia 用户 Store：token、用户信息、登录/退出/获取当前用户"],
        ["src/utils/request.js", "Axios 封装：JWT 请求头、Result 解包、401/403 统一处理、blob 下载支持"],
        ["src/utils/auth.js", "localStorage 凭证存取（grade_token / grade_user_info）"],
        ["src/utils/dict.js、download.js", "字典与格式化工具、CSV 文件下载工具"],
        ["src/api/auth.js、grade.js、basic.js", "后端接口封装"],
        ["src/layout/MainLayout.vue", "主布局：可折叠侧边栏、面包屑、顶部用户信息与退出、内容区"],
        ["src/views/**", "登录页、首页、教师成绩录入、管理员审核/统计/基础数据、学生成绩查询、403/404 页面"],
    ],
    widths=[4.6, 11.0],
)
h2("3.4 权限与安全设计")
h3("3.4.1 登录认证流程")
for t in [
    "登录：前端提交账号密码到 POST /api/auth/login，后端通过 AuthenticationManager（DaoAuthenticationProvider）调用 UserDetailsServiceImpl 查询 sys_user，并用 BCryptPasswordEncoder 比对密文；",
    "签发令牌：校验通过且账号启用后，使用 JJWT 生成 HS256 JWT（subject 为用户 ID，携带 username、realName、role 声明，默认 24 小时有效）；",
    "请求认证：JwtAuthenticationFilter 解析 Authorization: Bearer <token>，校验签名与过期时间，并回查数据库确认用户 ID 一致且账号启用，写入 SecurityContext；",
    "权限控制：在 Controller 类或方法上使用 @PreAuthorize(\"hasRole('ADMIN')\") 等方法级注解控制角色；业务层再校验数据归属（如教师只能操作本人教学班）；",
    "异常响应：未登录或令牌失效返回 401，角色/权限不足返回 403，均为统一 JSON（Result 结构）；账号禁用后登录返回 403，且旧令牌立即失效。",
]:
    bullet(t)
h3("3.4.2 角色权限矩阵")
caption("表 3-4 功能与角色权限矩阵")
add_table(
    ["功能", "管理员", "教师", "学生"],
    [
        ["登录 / 获取当前用户信息", "√", "√", "√"],
        ["查询本人所授教学班与学生名单", "—", "√", "—"],
        ["录入 / 修改成绩、提交审核", "—", "√（仅本人教学班）", "—"],
        ["多条件分页查询全部成绩", "√", "—", "—"],
        ["成绩审核（通过 / 驳回）", "√", "—", "—"],
        ["成绩统计与导出", "√", "—", "—"],
        ["查看本人成绩单 / GPA / 成绩分布", "—", "—", "√（仅本人、仅已通过）"],
        ["专业 / 班级 / 课程 / 用户管理", "√", "—", "—"],
    ],
    widths=[7.2, 2.6, 3.4, 2.6],
    center_cols=[0, 1, 2, 3],
)
h2("3.5 统一响应与异常处理")
para("后端所有 JSON 接口统一返回 Result<T> 结构：code 为状态码（200 表示成功），message 为提示信息，data 为业务数据；分页接口的 data 为 PageResult<T>（records、total、pageNum、pageSize、pages）。")
code_block(
    "public record Result<T>(int code, String message, T data) {\n"
    "    public static <T> Result<T> success(T data) { return new Result<>(200, \"操作成功\", data); }\n"
    "    public static <T> Result<T> success(String message, T data) { return new Result<>(200, message, data); }\n"
    "    public static <T> Result<T> error(int code, String message) { return new Result<>(code, message, null); }\n"
    "}\n"
    "public record PageResult<T>(List<T> records, long total, long pageNum, long pageSize, long pages) { ... }"
)
para("全局异常处理器（@RestControllerAdvice）将各类异常转换为统一的 JSON 响应：")
caption("表 3-5 全局异常处理")
add_table(
    ["异常类型", "HTTP 状态码", "返回消息示例"],
    [
        ["BusinessException（业务异常）", "取异常自带状态码（400/401/403/404）", "如“只能操作本人授课的教学班”“成绩已审核通过，不能修改”"],
        ["MethodArgumentNotValidException（参数校验失败）", "400", "如“平时成绩不能大于100”"],
        ["ConstraintViolationException", "400", "约束校验失败信息"],
        ["HttpMessageNotReadableException", "400", "请求体格式错误"],
        ["MethodArgumentTypeMismatchException / 缺少参数", "400", "参数格式错误 / 缺少必要参数"],
        ["AccessDeniedException（@PreAuthorize 拒绝）", "403", "无权限访问该资源"],
        ["DataIntegrityViolationException", "400", "数据约束校验失败，请检查数据是否重复或引用了无效数据"],
        ["NoResourceFoundException / 方法不支持", "404 / 405", "请求的资源不存在 / 不支持的请求方法"],
        ["Exception（未处理异常）", "500", "服务器内部错误（记录日志）"],
    ],
    widths=[6.2, 4.2, 5.2],
    center_cols=[1],
)

# ============================== 第4章 数据库设计 ==============================
h1("第4章 数据库设计")
h2("4.1 概念设计")
para(
    "系统涉及的主要实体包括：用户、学院、教师、专业、行政班级、学生、学期、课程、教学班、教学班授课对象、选课、成绩。"
    "实体间的主要关系如下表所示。"
)
caption("表 4-1 主要实体关系")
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
    widths=[4.8, 10.8],
)
h2("4.2 数据库表总览")
para("数据库名为 grade_management，字符集为 utf8mb4，排序规则为 utf8mb4_0900_ai_ci，存储引擎为 InnoDB，共 12 张表。")
caption("表 4-2 数据表总览")
TABLE_OVERVIEW = [
    ("sys_user", "用户表", "管理员、教师、学生统一账号（BCrypt 密码、角色、状态等）", "36"),
    ("college", "学院表", "学院代码、名称、状态", "4"),
    ("teacher", "教师信息表", "教师工号、所属学院、职称、状态", "5"),
    ("major", "专业表", "专业代码、名称、所属学院、学制", "3"),
    ("class_info", "行政班级表", "班级编号、名称、所属专业、年级、班号、班主任", "6"),
    ("student", "学生信息表", "学号、所属行政班级、入学年份、学籍状态", "30"),
    ("semester", "学期表", "学期编码、学年、学期、起止日期、是否当前学期", "3"),
    ("course", "课程表", "课程编号、名称、开课学院、性质、学分、学时、考核方式", "10"),
    ("teaching_class", "教学班表", "教学班编号、课程、教师、学期、容量、上课时间地点", "18"),
    ("teaching_class_class", "教学班授课对象表", "教学班面向的行政班级（联合主键）", "40"),
    ("enrollment", "选课表", "学生选课记录、选课时间、是否重修、选课状态", "175"),
    ("grade", "成绩表", "平时/期末/总评成绩、录入教师、录入时间、审核状态与审核人", "173"),
]
add_table(
    ["表名", "中文名称", "主要用途", "测试数据条数"],
    [[a, b, c, d] for a, b, c, d in TABLE_OVERVIEW],
    widths=[3.4, 2.6, 7.8, 1.8],
    center_cols=[0, 3],
)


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

h2("4.3 数据表结构")
para("下面按建表顺序列出 12 张表的字段结构及约束（字段注释与 sql/01_schema.sql 保持一致）。")
for idx, t in enumerate(schema_tables, start=1):
    h3(f"4.3.{idx} {t['name']}（{t['comment']}）")
    caption(f"表 4-{idx + 2} {t['name']} 表结构")
    add_table(
        ["字段名", "类型", "允许空", "默认值", "说明"],
        [[c[0], c[1], c[2], c[3], c[4]] for c in t["cols"]],
        widths=[3.1, 3.1, 1.4, 2.8, 5.2],
        font_size=8.5,
        center_cols=[2, 3],
    )
    for line in constraint_summary(t["cons"]):
        para(line, indent=False, size=9, line=1.3, after=2)

h2("4.4 数据库约束与索引设计")
for t in [
    "主键：所有业务表均使用 BIGINT UNSIGNED 自增主键（teaching_class_class 使用 (teaching_class_id, class_id) 联合主键）；",
    "唯一约束：用户名、工号、学号、学院代码/名称、专业代码、班级编号、课程编号、学期编码及 (学年, 学期)、(专业, 年级, 班号) 等均设置唯一约束；成绩表对 (teaching_class_id, student_id) 唯一，保证同一学生同一教学班只有一条成绩；选课表对 (teaching_class_id, student_id) 唯一，防止重复选课；",
    "外键约束：共 19 个外键，均采用 ON DELETE RESTRICT（班主任字段为 SET NULL，教学班授课对象为级联删除），防止误删历史成绩与教学数据；",
    "CHECK 约束：学期取值、起止日期先后、学分范围、教学班容量、成绩 0~100 分以及审核状态 0~3 等均设置 CHECK 约束；",
    "索引设计：针对常用查询字段建立索引，如成绩表的审核状态、学生、录入教师、审核人索引，教学班表的课程/教师/学期索引，用户表的角色、状态索引等；",
    "字符集与时间：统一 utf8mb4 字符集；创建时间默认 CURRENT_TIMESTAMP，更新时间自动更新。",
]:
    bullet(t)

h2("4.5 测试数据设计")
para(
    "测试数据脚本为 sql/02_data.sql，模拟了 3 个专业（计算机科学与技术、软件工程、数据科学与大数据技术）、6 个行政班级（每专业 2 个班、每班 5 人）、10 门课程、3 个学期的完整教学数据。"
    "数据规模如下表所示。"
)
caption("表 4-15 测试数据规模")
add_table(
    ["数据表", "记录数", "说明"],
    [
        ["sys_user", "36", "管理员 1 名、教师 5 名（T1001~T1005）、学生 30 名"],
        ["college / major / class_info", "4 / 3 / 6", "4 个学院，3 个专业，每个专业 2 个班级"],
        ["teacher / student", "5 / 30", "教师 5 名，学生 30 名（每班 5 人）"],
        ["semester", "3", "2024-2025学年第二学期（历史）、2025-2026学年第一学期（当前）、2025-2026学年第二学期（未来）"],
        ["course", "10", "高数、大英、C 语言、数据结构、数据库原理、软件工程导论、计算机网络、Python、大数据导论、概率论与数理统计"],
        ["teaching_class", "18", "上学期 9 个、本学期常规 6 个、本学期重修班 3 个"],
        ["teaching_class_class", "40", "教学班面向的行政班级关联"],
        ["enrollment", "175", "选课记录，其中 5 条为重修选课（is_retake = 1）"],
        ["grade", "173", "成绩记录（含 2 条已选课但尚未录入的成绩）"],
    ],
    widths=[4.6, 2.0, 9.0],
    center_cols=[0, 1],
)
para("演示账号（密码明文均为 123456，数据库中以 BCrypt 密文存储，36 个账号各自使用独立随机盐值）：")
caption("表 4-16 演示账号")
add_table(
    ["角色", "账号", "说明"],
    [
        ["管理员", "admin", "系统管理员，可管理基础数据、审核成绩、查看统计"],
        ["教师", "T1001 ~ T1005", "T1001 张明华、T1002 李静、T1003 赵晓梅、T1004 王雅琪、T1005 陈立新"],
        ["学生", "2023010101 ~ 2023030205", "六个班级的学号（如 2023010101 王浩然）"],
    ],
    widths=[2.0, 4.2, 9.4],
    center_cols=[0],
)
para("成绩业务状态覆盖如下（总评 = 平时 × 40% + 期末 × 60%，全量成绩记录公式校验偏差为 0）：")
caption("表 4-17 成绩业务状态覆盖")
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
    widths=[4.6, 11.0],
)

# ============================== 第5章 系统详细设计与实现 ==============================
h1("第5章 系统详细设计与实现")
h2("5.1 认证授权模块")
para("认证授权模块对应 backend 中的 config、security、utils、service(AuthService) 与 controller(AuthController)。主要接口如下表。")
caption("表 5-1 认证接口")
add_table(
    ["方法", "路径", "权限", "说明"],
    [
        ["POST", "/api/auth/login", "匿名", "账号密码登录，返回 token、tokenType、expiresIn 与 userInfo"],
        ["GET", "/api/auth/me", "已登录", "获取当前登录用户信息"],
        ["POST", "/api/auth/logout", "已登录", "退出登录提示（无状态 JWT 由前端清理本地令牌）"],
        ["GET", "/api/health", "匿名", "健康检查接口，用于 Docker 健康检查与连通性测试"],
    ],
    widths=[1.5, 3.6, 1.8, 8.7],
    center_cols=[0, 2],
)
para("权限控制在 Controller 层通过 @PreAuthorize 注解声明，示例：")
code_block(
    "@PreAuthorize(\"hasRole('TEACHER')\")\n"
    "@PostMapping(\"/grades/save\")\n"
    "public Result<Void> saveGrades(@AuthenticationPrincipal LoginUser loginUser,\n"
    "                              @Valid @RequestBody GradeSaveRequest request) {\n"
    "    teacherGradeService.saveGrades(loginUser.getId(), request);\n"
    "    return Result.success(\"成绩保存成功\", null);\n"
    "}\n"
    "// 管理员：@PreAuthorize(\"hasRole('ADMIN')\")  学生：@PreAuthorize(\"hasRole('STUDENT')\")"
)
h2("5.2 教师端成绩录入")
para("教师端核心接口如下表，业务流程为：选择教学班 → 加载学生名单 → 编辑平时/期末成绩（实时计算总评）→ 保存更改（仅提交有改动的行）→ 提交审核。")
caption("表 5-2 教师端成绩接口")
add_table(
    ["方法", "路径", "说明"],
    [
        ["GET", "/api/teacher/teaching-classes?semesterId=", "查询本人所授教学班（含选课人数、已录入数、待审核/已通过/已驳回数量）"],
        ["GET", "/api/teacher/teaching-classes/{teachingClassId}/students", "查询教学班学生名单及已有成绩（未录入学生成绩为空）"],
        ["POST", "/api/teacher/grades/save", "批量录入/修改平时与期末成绩，自动计算总评，状态置为未提交（草稿）"],
        ["POST", "/api/teacher/grades/submit", "提交教学班草稿/已驳回成绩进入待审核状态"],
    ],
    widths=[1.5, 7.0, 7.1],
    center_cols=[0],
)
para("业务规则：① 只能操作本人授课的教学班；② 已审核通过（2）的成绩不可修改；③ 修改待审核或已驳回成绩会清空审核信息并回到草稿状态；④ 提交审核要求所有在选学生均已录入完整成绩，且存在草稿/已驳回记录可提交；⑤ 重修学生的成绩备注自动标记为“重修”。总评计算工具类如下：")
code_block(
    "public static BigDecimal calcTotal(BigDecimal usualScore, BigDecimal finalScore) {\n"
    "    if (usualScore == null || finalScore == null) return null;\n"
    "    return usualScore.multiply(new BigDecimal(\"0.4\"))\n"
    "            .add(finalScore.multiply(new BigDecimal(\"0.6\")))\n"
    "            .setScale(2, RoundingMode.HALF_UP);\n"
    "}"
)
add_image("frontend-teacher-grade-entry.png", "图 5-1 教师成绩录入页面（T1001 张明华）")
h2("5.3 管理员端成绩查询、审核与统计")
caption("表 5-3 管理员端成绩接口")
add_table(
    ["方法", "路径", "说明"],
    [
        ["GET", "/api/admin/grades/page", "多条件分页查询：pageNum、pageSize、majorId、classId、courseId、semesterId、teachingClassId、auditStatus、keyword"],
        ["POST", "/api/admin/grades/audit", "批量审核：gradeIds、action（APPROVE/REJECT）、remark（驳回时必填）"],
        ["GET", "/api/admin/grades/statistics", "成绩统计（仅审核通过）：总数、平均/最高/最低分、及格率、优秀率、分数段分布、按教学班汇总"],
        ["GET", "/api/admin/grades/export", "导出当前筛选条件的成绩明细 CSV（UTF-8 BOM）"],
        ["GET", "/api/admin/grades/statistics/export", "导出按教学班汇总的统计 CSV"],
        ["GET", "/api/admin/grades/filter-options", "专业/班级/课程/学期下拉选项"],
    ],
    widths=[1.5, 6.0, 8.1],
    center_cols=[0],
)
para(
    "分页查询通过 MyBatis-Plus 分页插件与自定义 XML 实现多表关联（成绩 → 教学班 → 课程/学期/教师 → 学生 → 用户/班级 → 专业），"
    "支持专业、班级、课程、学期、教学班、审核状态与学号/姓名关键字组合筛选；班级选项随专业联动。审核仅允许对待审核（1）记录操作，通过后置为已通过（2）并记录审核人、审核时间与意见，驳回必须填写意见（3）。"
    "统计仅基于审核通过成绩，及格率 = 总评≥60 人数占比，优秀率 = 总评≥90 人数占比，分数段划分为优秀（90-100）、良好（80-89）、中等（70-79）、及格（60-69）、不及格（0-59）。"
)
add_image("frontend-admin-grade-manage.png", "图 5-2 管理员成绩查询与审核页面")
add_image("frontend-admin-statistics.png", "图 5-3 管理员成绩统计页面")
h2("5.4 学生端成绩查询")
caption("表 5-4 学生端成绩接口")
add_table(
    ["方法", "路径", "说明"],
    [
        ["GET", "/api/student/grades/transcript?semesterId=", "本人成绩单（仅审核通过成绩），可按学期筛选"],
        ["GET", "/api/student/grades/gpa?semesterId=", "总 GPA 与各学期 GPA（4.0 制，按学分加权）"],
        ["GET", "/api/student/grades/distribution?semesterId=", "成绩分布（优秀/良好/中等/及格/不及格）及平均、最高、最低分"],
    ],
    widths=[1.5, 7.6, 6.5],
    center_cols=[0],
)
para("学生身份取自 JWT 中的当前用户（student.user_id = 当前用户 ID），不接受他人学生 ID 参数，从接口层面保证学生只能查询本人数据。GPA 采用 4.0 制绩点并按学分加权：GPA = Σ(课程绩点 × 学分) / Σ学分；相同课程多次修读（重修）时，按已通过成绩分别计入。绩点换算规则如下：")
caption("表 5-5 百分制成绩与绩点换算（4.0 制）")
add_table(
    ["成绩区间（总评）", "绩点", "成绩区间（总评）", "绩点"],
    [
        ["90 ~ 100", "4.0", "72 ~ 74.99", "2.3"],
        ["85 ~ 89.99", "3.7", "68 ~ 71.99", "2.0"],
        ["82 ~ 84.99", "3.3", "64 ~ 67.99", "1.5"],
        ["78 ~ 81.99", "3.0", "60 ~ 63.99", "1.0"],
        ["75 ~ 77.99", "2.7", "60 以下", "0"],
    ],
    widths=[3.9, 3.9, 3.9, 3.9],
    center_cols=[0, 1, 2, 3],
)
para("前端学生成绩页面展示 KPI 卡片（总 GPA、学分加权平均分、已修学分、课程门次）、ECharts 成绩趋势折线图（各学期加权平均分与 GPA 双 Y 轴）、成绩分布环形图以及成绩单明细表格。")
add_image("frontend-student-grades.png", "图 5-4 学生成绩查询页面（王浩然，含 ECharts 图表）")
h2("5.5 基础数据管理模块")
caption("表 5-6 基础数据管理接口（均要求 ADMIN 角色）")
add_table(
    ["模块", "接口", "说明"],
    [
        ["选项", "GET /api/admin/basic/options", "学院/专业/班级/教师下拉选项"],
        ["专业", "GET /api/admin/majors/page、POST /api/admin/majors、PUT/DELETE /api/admin/majors/{id}", "分页查询、新增、修改、删除（有班级时禁止删除）"],
        ["班级", "GET /api/admin/classes/page、POST /api/admin/classes、PUT/DELETE /api/admin/classes/{id}", "分页查询、新增、修改、删除（有学生或被教学班引用时禁止删除）"],
        ["课程", "GET /api/admin/courses/page、POST /api/admin/courses、PUT/DELETE /api/admin/courses/{id}", "分页查询、新增、修改、删除（已开设教学班时禁止删除）"],
        ["用户", "GET /api/admin/users/page、POST /api/admin/users、PUT /api/admin/users/{id}、PUT /api/admin/users/{id}/reset-password", "分页查询（不返回密码）、新增、修改基本信息与启停、重置密码为 123456"],
    ],
    widths=[1.4, 8.0, 6.2],
    center_cols=[0],
)
para(
    "用户管理支持按角色同步创建教师/学生档案：新增教师时需选择所属学院（可填写工号、职称，工号为空默认同账号）；"
    "新增学生时需选择所属班级（学号为空默认同账号，入学年份默认取班级年级）；初始密码为空时默认 123456。"
    "前端对删除有引用的数据会给出友好提示；用户列表通过 UserVO 返回，确保密码密文不会泄露。"
)
add_image("frontend-admin-basic-data.png", "图 5-5 基础数据管理页面（专业管理 Tab）")
h2("5.6 前端界面与交互设计")
para("前端使用 Vue 3 Composition API（<script setup>）开发，Element Plus 提供组件，页面统一采用卡片式布局与过渡动画：")
for t in [
    "登录页：左侧品牌展示 + 右侧登录表单的卡片式布局，支持演示账号一键填充、表单校验与登录 loading；860px 以下隐藏品牌区显示移动端标题；",
    "主布局：el-container 结构，深色侧边栏（220px ↔ 64px 折叠并持久化折叠状态，窗口宽度 <992px 自动折叠）、顶栏面包屑、角色标签、用户头像/姓名/账号与退出下拉菜单；",
    "路由守卫：未登录访问受保护页面跳转 /login 并携带 redirect；已登录但本地缺少用户信息时调用 /auth/me 拉取；角色不满足 meta.roles 跳转 /403；已登录访问 /login 直接进入首页；",
    "动态菜单：菜单路由 meta.roles 按当前角色过滤，管理员显示首页/成绩查询与审核/成绩统计/基础数据管理，教师显示首页/成绩录入，学生显示首页/我的成绩；",
    "Axios 封装：自动携带 Authorization: Bearer token；响应拦截解包 Result；401 清除本地凭证并跳转登录页；403 提示无权限；blob 响应支持 CSV 下载；",
    "交互细节：成绩录入表实时计算总评、修改行高亮、未保存提示与提交前校验；管理员表格支持多选仅待审核行、批量通过/驳回、详情弹窗；学生页图表随窗口 resize 自适应。",
]:
    bullet(t)
add_image("frontend-login.png", "图 5-6 系统登录页面")
add_image("frontend-dashboard-admin.png", "图 5-7 管理员首页（角色动态菜单）")

# ============================== 第6章 系统测试 ==============================
h1("第6章 系统测试")
h2("6.1 测试环境")
para("测试环境：Windows 11；JDK 17.0.20（Temurin）；Maven 3.9.16；MySQL 8.0.41；Node.js 24.21.0 + pnpm 11.7.0；浏览器为 Microsoft Edge（含无头模式用于页面渲染检查）；后端服务端口 8080，前端开发服务器端口 5173。")
h2("6.2 后端接口测试")
para("使用接口请求工具（curl）对认证授权、成绩管理、基础数据管理等接口进行了测试，主要测试用例如下表。")
caption("表 6-1 主要接口测试记录")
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
        ["T15", "管理员驳回成绩", "不填意见返回 400；填写意见成功置为已驳回", "通过"],
        ["T16", "管理员对已通过成绩再次审核", "400，提示只能审核待审核状态成绩", "通过"],
        ["T17", "管理员查询成绩统计（学期 1）", "110 条，平均 77.36、最高 93.60、最低 50.60、及格率 95.45%、优秀率 3.64%，按教学班 9 行", "通过"],
        ["T18", "导出成绩明细 CSV / 统计 CSV", "200，UTF-8 BOM，明细表头+110 行、统计表头+9 行", "通过"],
        ["T19", "学生王浩然查看成绩单、GPA、分布", "5 条已通过成绩；GPA 2.77、加权平均 77.39、学分 17；分布良好 1、中等 4", "通过"],
        ["T20", "基础数据：专业/班级/课程新增→修改→删除，重复编码、删除被引用数据", "操作成功；重复编码返回 400；存在引用时禁止删除并提示原因", "通过"],
        ["T21", "用户管理：新建学生/教师用户→登录→修改→重置密码→禁用", "登录成功；重置后密码 123456 可登录；禁用后登录 403；角色不合法或账号重复返回 400", "通过"],
    ],
    widths=[1.2, 6.2, 5.2, 3.0],
    center_cols=[0, 3],
)
h2("6.3 前端页面测试")
para("前端执行 pnpm build 构建成功；使用无头 Edge 渲染各页面并检查 DOM 内容，同时保存页面截图（见 docs/screenshots）。测试结果如下表。")
caption("表 6-2 前端页面测试记录")
add_table(
    ["页面", "验证内容", "结果"],
    [
        ["登录页", "页面渲染、欢迎登录文案、演示账号按钮、表单校验", "通过"],
        ["管理员首页", "侧边栏菜单仅显示管理员菜单（首页/成绩查询与审核/成绩统计/基础数据管理）、用户信息/角色标签、面包屑", "通过"],
        ["教师成绩录入页", "加载本人教学班列表、学生名单表格、40%/60% 总评提示、保存与提交按钮、状态标签", "通过"],
        ["管理员审核页", "多条件筛选下拉、共 173 条分页、表格显示学号/姓名/课程/平时/期末/总评/状态、批量通过/驳回/详情、导出", "通过"],
        ["成绩统计页", "KPI 卡片、分数段分布进度条、按教学班统计表、导出统计按钮", "通过"],
        ["基础数据管理页", "专业/班级/课程/用户四个 Tab，专业表格显示 3 个专业及所属学院，新增专业按钮", "通过"],
        ["学生成绩页", "KPI 卡片、2 个 ECharts canvas（趋势折线图 + 分布环形图）、成绩单表格", "通过"],
        ["路由守卫", "未登录访问 /teacher/grades 跳转登录页；教师访问 /admin/grades 跳转 403；学生访问 /teacher/grades 跳转 403；未知路径显示 404", "通过"],
    ],
    widths=[2.6, 12.0, 1.2],
    center_cols=[0, 2],
)
h2("6.4 数据一致性与安全性检查")
caption("表 6-3 数据一致性与安全性检查")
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
    widths=[3.4, 9.0, 2.8],
    center_cols=[0, 2],
)
h2("6.5 测试结论")
para("测试结果表明：系统的认证授权、角色权限、教师成绩录入与提交审核、管理员多条件查询/审核/统计/导出、学生成绩单/GPA/成绩分布、基础数据管理以及前端页面交互均工作正常；"
     "前后端接口字段与权限约定一致，测试数据覆盖的主要业务状态均可正确展示与流转，系统达到了课程设计的预期目标。")
para("此外，系统已在 Windows 11 + Docker Desktop 环境中完成容器化部署验证：三个容器均为 healthy，通过 Nginx 访问前端与 /api 接口正常，登录后可查询到 173 条成绩数据。")

# ============================== 第7章 系统部署 ==============================
h1("第7章 系统部署")
h2("7.1 部署架构与文件")
para("项目提供完整的 Docker 部署方案，包含 MySQL 8、Spring Boot 后端、Nginx 前端三个容器服务，通过自定义桥接网络 grade_management_net 互通，MySQL 数据通过命名卷 grade_management_mysql_data 持久化。相关文件如下：")
caption("表 7-1 部署文件清单")
add_table(
    ["文件", "说明"],
    [
        ["backend/Dockerfile", "后端多阶段构建：maven:3.9-eclipse-temurin-17 构建 → eclipse-temurin:17-jre 运行，内置 curl 健康检查"],
        ["frontend/Dockerfile", "前端多阶段构建：node:24-alpine + pnpm 11 构建 → nginx:stable-alpine 托管 dist"],
        ["frontend/nginx.conf", "SPA History 路由回退（try_files $uri $uri/ /index.html）、/api 反向代理到 backend:8080、静态资源缓存与 Gzip"],
        ["docker-compose.yml", "编排 mysql、backend、frontend 三个服务，配置网络、数据卷、环境变量与健康检查"],
        [".env.example", "环境变量示例（数据库密码、JWT 密钥、端口等）"],
        ["backend/settings.xml", "Docker 构建阶段使用的 Maven 配置（阿里云公共镜像，加速依赖下载）"],
        ["sql/01_schema.sql、sql/02_data.sql", "挂载到 MySQL 初始化目录，首次启动自动建表并导入测试数据"],
        ["docs/DOCKER_DEPLOY.md", "部署指南：架构、启动命令、访问方式、运维命令与常见问题"],
    ],
    widths=[4.6, 11.0],
)
h2("7.2 服务编排设计")
caption("表 7-2 Docker Compose 服务与端口")
add_table(
    ["服务", "镜像 / 构建", "容器端口", "宿主机端口（默认）", "说明"],
    [
        ["mysql", "mysql:8.0", "3306", "13306（MYSQL_HOST_PORT）", "MySQL 8，挂载 mysql_data 卷与 SQL 初始化脚本，健康检查 mysqladmin ping"],
        ["backend", "build ./backend", "8080", "18080（BACKEND_PORT）", "Spring Boot 后端，环境变量注入 DB_HOST=mysql 等，健康检查 /api/health"],
        ["frontend", "build ./frontend", "80", "80（WEB_PORT）", "Nginx 托管前端并反向代理 /api；依赖 backend 健康后启动"],
    ],
    widths=[1.8, 2.8, 1.6, 3.4, 6.0],
    center_cols=[0, 2, 3],
)
para("后端通过环境变量 DB_HOST、DB_PORT、DB_NAME、DB_USERNAME、DB_PASSWORD、JWT_SECRET 覆盖 application.yml 中的默认值，容器内时区统一设置为 Asia/Shanghai。compose 启动顺序为 mysql（healthy）→ backend（healthy）→ frontend。")
h2("7.3 启动命令与访问方式")
code_block(
    "# 在项目根目录执行\n"
    "Copy-Item .env.example .env   # 可选：修改数据库密码、JWT 密钥与端口\n"
    "docker compose up -d --build   # 构建并后台启动全部服务\n"
    "docker compose ps              # 查看服务健康状态\n"
    "docker compose logs -f backend # 查看后端日志\n"
    "docker compose down            # 停止并移除容器（保留数据卷）\n"
    "docker compose down -v         # 同时删除数据卷（清空数据库）"
)
para("启动后访问前端 http://localhost（如宿主机 80 端口被占用，可在 .env 中设置 WEB_PORT），后端健康检查 http://localhost:18080/api/health。演示账号为 admin、T1001、2023010101，密码均为 123456。")
para("系统已在 Windows 11 + Docker Desktop 29.10.2（WSL 3.0.5、Docker Compose v5.8.1）环境中完成实际部署验证：执行 docker compose up -d --build 后，grade-management-mysql-1、grade-management-backend-1、grade-management-frontend-1 三个容器均处于 healthy 状态；经 Nginx 访问 http://localhost/api/health 返回 UP，使用 admin / 123456 登录成功，管理员成绩分页接口返回 173 条数据，SPA History 路由 /teacher/grades 正常回退到 index.html。构建阶段后端 Dockerfile 通过 backend/settings.xml 使用阿里云 Maven 镜像加速依赖下载，Docker Desktop 配置了国内镜像加速（daocloud、1ms、1panel、xuanyuan）以拉取基础镜像。")
add_image("docker-login.png", "图 7-1 Docker 部署后通过 http://localhost 访问的登录页面")

# ============================== 第8章 总结与展望 ==============================
h1("第8章 总结与展望")
h2("8.1 工作总结")
para(
    "本课程设计完成了大学成绩管理系统的需求分析、数据库设计、后端实现、前端实现、测试与部署方案编写。"
    "系统实现了管理员、教师、学生三类角色的完整业务闭环：管理员维护专业/班级/课程/用户等基础数据，查询、审核并统计导出成绩；"
    "教师录入并提交本人教学班的成绩；学生查询个人成绩单、GPA 与成绩分布。"
    "系统使用 JWT + Spring Security 实现无状态认证与 RBAC 权限控制，使用 MyBatis-Plus 与多表关联 XML 实现灵活的成绩查询与统计，"
    "使用 Vue 3 + Element Plus + ECharts 实现响应式界面与图表展示，并提供 Docker Compose 一键部署方案。"
)
h2("8.2 不足与改进方向")
for t in [
    "Docker 部署已在 Windows 11 + Docker Desktop（WSL2）环境中实际运行验证；如需在 Linux 服务器或生产环境部署，可进一步调整资源限制、日志与镜像加速配置；",
    "教学班管理、选课管理、学期管理、学院管理目前以数据库表与测试数据形式存在，尚未提供对应的管理页面，后续可补充开课、选课等模块；",
    "成绩修改与审核过程可增加独立的操作日志表，以支持更完整的审计追溯；",
    "可引入 Excel 模板导入/导出与批量成绩校验，提高教务人员使用效率；",
    "可补充单元测试与自动化接口测试覆盖率，针对并发提交、成绩修改等场景增加乐观锁或事务控制；",
    "生产环境需进一步完善 HTTPS、密钥管理、数据库备份与日志监控等措施。",
]:
    bullet(t)
h2("8.3 收获")
para("通过本次课程设计，进一步熟悉了 Spring Boot 4、Spring Security、MyBatis-Plus、Vue 3、Pinia、Element Plus、ECharts 与 Docker 等主流技术在实际项目中的综合应用，"
     "掌握了前后端分离项目的接口设计、权限控制、数据一致性与部署方案设计方法，提升了工程实践与问题排查能力。")

h1("参考文献")
refs = [
    "[1] Spring Boot 官方文档[EB/OL]. https://docs.spring.io/spring-boot/",
    "[2] Spring Security 官方文档[EB/OL]. https://docs.spring.io/spring-security/reference/",
    "[3] MyBatis-Plus 官方文档[EB/OL]. https://baomidou.com/",
    "[4] Vue.js 3 官方文档[EB/OL]. https://cn.vuejs.org/",
    "[5] Element Plus 官方文档[EB/OL]. https://element-plus.org/zh-CN/",
    "[6] Vue Router 官方文档[EB/OL]. https://router.vuejs.org/zh/",
    "[7] Pinia 官方文档[EB/OL]. https://pinia.vuejs.org/zh/",
    "[8] Apache ECharts 官方文档[EB/OL]. https://echarts.apache.org/zh/index.html",
    "[9] MySQL 8.0 参考手册[EB/OL]. https://dev.mysql.com/doc/refman/8.0/en/",
    "[10] Docker 官方文档[EB/OL]. https://docs.docker.com/",
    "[11] Nginx 官方文档[EB/OL]. https://nginx.org/en/docs/",
    "[12] RFC 7519 JSON Web Token (JWT)[S]. IETF, 2015.",
]
for r in refs:
    para(r, indent=False, size=10.5, line=1.4, after=2)

h1("附录")
h2("附录 A 项目目录结构")
code_block(
    "javaweb课程设计/\n"
    "├── backend/                     # Spring Boot 4 后端（Maven 项目）\n"
    "│   ├── pom.xml  Dockerfile  .dockerignore\n"
    "│   └── src/main/java/com/university/grade/\n"
    "│       ├── controller/ service/ mapper/ entity/ dto/ vo/\n"
    "│       └── config/ security/ utils/ common/\n"
    "├── frontend/                    # Vue 3 前端（Vite 项目）\n"
    "│   ├── package.json  vite.config.js  Dockerfile  nginx.conf\n"
    "│   └── src/  api/ components/ layout/ router/ stores/ utils/ views/\n"
    "├── sql/                         # 01_schema.sql 建表脚本、02_data.sql 测试数据\n"
    "├── docs/                        # 部署文档、页面截图、AI 使用说明等\n"
    "├── docker-compose.yml  .env.example  .gitignore\n"
    "└── 提交材料/                    # 源码压缩包、设计报告、AI 对话记录"
)
h2("附录 B 演示账号")
caption("表 B-1 演示账号一览")
add_table(
    ["角色", "账号", "默认密码"],
    [
        ["管理员", "admin", "123456"],
        ["教师", "T1001、T1002、T1003、T1004、T1005", "123456"],
        ["学生", "2023010101 ~ 2023010105（计科2301）、2023010201 ~ 2023010205（计科2302）、2023020101 ~ 2023030205（其余班级）", "123456"],
    ],
    widths=[1.8, 11.4, 2.4],
    center_cols=[0, 2],
)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes")
headings_out = os.environ.get("HEADINGS_OUT")
if headings_out:
    with open(headings_out, "w", encoding="utf-8") as f:
        json.dump(HEADINGS, f, ensure_ascii=False, indent=1)
    print("headings written:", headings_out, len(HEADINGS))
