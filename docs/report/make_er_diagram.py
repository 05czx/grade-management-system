# -*- coding: utf-8 -*-
"""绘制大学成绩管理系统 E-R 图（主要实体与联系）为 PNG。"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1780, 860
BG = (255, 255, 255)
BOX_BORDER = (47, 85, 151)
BOX_FILL = (255, 255, 255)
TITLE_FILL = (219, 229, 241)
TEXT = (31, 41, 55)
EDGE = (107, 114, 128)
LABEL_BG = (255, 255, 255)

FONT_TITLE = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_FIELD = r"C:\Windows\Fonts\msyh.ttc"

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

f_title = ImageFont.truetype(FONT_TITLE, 23)
f_field = ImageFont.truetype(FONT_FIELD, 15)
f_label = ImageFont.truetype(FONT_FIELD, 16)

BOX_W, BOX_H = 300, 150
COLS = {1: 40, 2: 500, 3: 960, 4: 1420}
ROWS = {1: 70, 2: 330, 3: 590}

BOXES = {
    "sys_user": (1, 1, "用户 sys_user", ["id, username, real_name", "role, status"]),
    "college": (2, 1, "学院 college", ["id, college_code", "college_name, status"]),
    "semester": (3, 1, "学期 semester", ["id, semester_code", "academic_year, term"]),
    "course": (4, 1, "课程 course", ["id, course_code, credit", "course_type, assessment_type"]),
    "teacher": (1, 2, "教师 teacher", ["id, user_id, teacher_no", "college_id, title"]),
    "major": (2, 2, "专业 major", ["id, major_code, college_id", "major_name, duration"]),
    "class_info": (3, 2, "行政班级 class_info", ["id, class_code, major_id", "grade_year, class_no"]),
    "teaching_class": (4, 2, "教学班 teaching_class", ["id, teaching_code, course_id", "teacher_id, semester_id"]),
    "student": (1, 3, "学生 student", ["id, user_id, student_no", "class_id, enroll_year"]),
    "enrollment": (2, 3, "选课 enrollment", ["id, teaching_class_id", "student_id, is_retake, status"]),
    "grade": (3, 3, "成绩 grade", ["id, teaching_class_id, student_id", "usual/final/total_score", "audit_status, remark"]),
    "tcc": (4, 3, "教学班授课对象", ["teaching_class_id", "class_id"]),
}

# 联系（折线；标签位置）
EDGES = [
    ([(190, 220), (190, 330)], "1 : 1 用户档案", (200, 275)),
    ([(650, 220), (650, 330)], "1 : N 下设", (660, 275)),
    ([(650, 70), (650, 35), (1570, 35), (1570, 70)], "1 : N 开设", (1110, 35)),
    ([(1570, 220), (1570, 330)], "1 : N 开课", (1580, 275)),
    ([(1200, 220), (1200, 255), (1500, 255), (1500, 330)], "1 : N 安排", (1350, 255)),
    ([(300, 480), (300, 520), (1470, 520), (1470, 480)], "1 : N 授课", (900, 520)),
    ([(800, 405), (960, 405)], "1 : N", (880, 395)),
    ([(1000, 480), (1000, 560), (170, 560), (170, 590)], "1 : N 包含", (600, 560)),
    ([(40, 120), (20, 120), (20, 665), (40, 665)], "1 : 1", (25, 540)),
    ([(340, 665), (500, 665)], "1 : N 选课", (420, 655)),
    ([(1620, 480), (1620, 545), (700, 545), (700, 590)], "1 : N", (1150, 545)),
    ([(1540, 480), (1540, 530), (1180, 530), (1180, 590)], "1 : N 成绩", (1360, 530)),
    ([(190, 740), (190, 790), (1100, 790), (1100, 740)], "1 : N 取得", (650, 790)),
    ([(1570, 480), (1570, 590)], "1 : N 面向", (1530, 555)),
    ([(1260, 430), (1340, 430), (1340, 665), (1420, 665)], "N : M 面向", (1340, 640)),
]


def draw_edge(points, label, label_xy):
    d.line(points, fill=EDGE, width=3)
    for (x, y) in (points[0], points[-1]):
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=EDGE)
    # 标签白底
    bbox = d.textbbox((0, 0), label, font=f_label)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    lx, ly = label_xy
    d.rounded_rectangle([lx - tw / 2 - 6, ly - th / 2 - 4, lx + tw / 2 + 6, ly + th / 2 + 4],
                        radius=6, fill=LABEL_BG)
    d.text((lx - tw / 2, ly - th / 2 - 2), label, font=f_label, fill=(31, 41, 55))


def draw_box(x, y, title, fields):
    # 阴影
    d.rounded_rectangle([x + 4, y + 5, x + BOX_W + 4, y + BOX_H + 5], radius=12, fill=(229, 231, 235))
    d.rounded_rectangle([x, y, x + BOX_W, y + BOX_H], radius=12, fill=BOX_FILL, outline=BOX_BORDER, width=3)
    # 标题栏
    d.rounded_rectangle([x, y, x + BOX_W, y + 44], radius=12, fill=TITLE_FILL)
    d.rectangle([x, y + 30, x + BOX_W, y + 44], fill=TITLE_FILL)
    d.line([(x, y + 44), (x + BOX_W, y + 44)], fill=BOX_BORDER, width=2)
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text((x + BOX_W / 2 - (tb[2] - tb[0]) / 2, y + 22 - (tb[3] - tb[1]) / 2 - 2), title,
           font=f_title, fill=TEXT)
    ty = y + 56
    for line in fields:
        fb = d.textbbox((0, 0), line, font=f_field)
        d.text((x + BOX_W / 2 - (fb[2] - fb[0]) / 2, ty), line, font=f_field, fill=TEXT)
        ty += 26


# 先画线再画框（线在框下方）
for pts, label, lxy in EDGES:
    draw_edge(pts, label, lxy)

for key, (col, row, title, fields) in BOXES.items():
    draw_box(COLS[col], ROWS[row], title, fields)

# 图例说明
d.text((40, H - 26), "说明：方框为主要实体（括号内为表名 / 主要字段），连线标注实体间联系及基数（1:1、1:N、N:M）；完整字段见表 3-8～表 3-19。",
       font=ImageFont.truetype(FONT_FIELD, 14), fill=(90, 100, 110))

out = r"C:\Users\lenovo\Desktop\javaweb课程设计\docs\screenshots\er-diagram.png"
img.save(out, "PNG")
print("saved", out)
