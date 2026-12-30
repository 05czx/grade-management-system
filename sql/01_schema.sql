-- =============================================================================
-- 大学成绩管理系统（University Grade Management System）
-- 数据库建表脚本
-- -----------------------------------------------------------------------------
-- 数据库版本 : MySQL 8.0+（使用 CHECK 约束、utf8mb4_0900_ai_ci 排序规则）
-- 字符集     : utf8mb4
-- 存储引擎   : InnoDB
-- 表数量     : 12
--
-- 表清单：
--   1. sys_user               用户表（管理员 / 教师 / 学生统一账号）
--   2. college                学院表
--   3. teacher                教师信息表
--   4. major                  专业表
--   5. class_info             行政班级表
--   6. student                学生信息表
--   7. semester               学期表（学年 / 学期 / 起止日期 / 当前学期标识）
--   8. course                 课程表
--   9. teaching_class         教学班表（课程 + 教师 + 学期 的开课记录，含学年/学期冗余字段）
--  10. teaching_class_class   教学班授课对象表（教学班面向的行政班级）
--  11. enrollment             选课表（学生选课记录）
--  12. grade                  成绩表（平时/期末/总评，录入教师，审核状态）
--
-- 设计说明：
--   * 账号与档案分离：sys_user 存登录账号与角色，teacher / student 存业务档案；
--   * 学期/学年：semester 表统一维护学年与学期，teaching_class 关联学期并冗余
--     academic_year、term 字段；成绩通过教学班归属到具体学年学期，便于按学期查询统计；
--   * 成绩审核：grade.audit_status 取值 0-未提交(草稿)、1-待审核、2-已通过、3-已驳回，
--     审核通过后成绩不可再修改（由业务层控制）；
--   * 所有外键默认 ON DELETE RESTRICT，防止误删历史教学数据；
--   * 所有字段均带 COMMENT 注释。
--
-- 执行方式：mysql -u root -p --default-character-set=utf8mb4 < 01_schema.sql
-- =============================================================================

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS grade_management
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE grade_management;

-- 按依赖关系逆序删除，保证脚本可重复执行
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS grade;
DROP TABLE IF EXISTS enrollment;
DROP TABLE IF EXISTS teaching_class_class;
DROP TABLE IF EXISTS teaching_class;
DROP TABLE IF EXISTS course;
DROP TABLE IF EXISTS semester;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS class_info;
DROP TABLE IF EXISTS major;
DROP TABLE IF EXISTS teacher;
DROP TABLE IF EXISTS college;
DROP TABLE IF EXISTS sys_user;
SET FOREIGN_KEY_CHECKS = 1;

-- =============================================================================
-- 1. 用户表（管理员 / 教师 / 学生统一账号）
-- =============================================================================
CREATE TABLE sys_user (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID（主键）',
    username        VARCHAR(50)     NOT NULL                COMMENT '登录账号（管理员账号 / 教师工号 / 学生学号）',
    password        VARCHAR(100)    NOT NULL                COMMENT '登录密码（BCrypt 加密后的密文）',
    real_name       VARCHAR(50)     NOT NULL                COMMENT '真实姓名',
    role            ENUM('ADMIN','TEACHER','STUDENT') NOT NULL COMMENT '角色：ADMIN-管理员，TEACHER-教师，STUDENT-学生',
    gender          TINYINT         NOT NULL DEFAULT 0      COMMENT '性别：0-未知，1-男，2-女',
    phone           VARCHAR(20)     DEFAULT NULL            COMMENT '手机号',
    email           VARCHAR(100)    DEFAULT NULL            COMMENT '电子邮箱',
    avatar          VARCHAR(255)    DEFAULT NULL            COMMENT '头像地址',
    status          TINYINT         NOT NULL DEFAULT 1      COMMENT '账号状态：1-启用，0-禁用',
    last_login_time DATETIME        DEFAULT NULL            COMMENT '最后登录时间',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_username (username),
    KEY idx_user_role (role),
    KEY idx_user_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户表（管理员、教师、学生统一账号）';

-- =============================================================================
-- 2. 学院表
-- =============================================================================
CREATE TABLE college (
    id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '学院ID（主键）',
    college_code VARCHAR(20)     NOT NULL                COMMENT '学院代码（如 CS）',
    college_name VARCHAR(100)    NOT NULL                COMMENT '学院名称',
    status       TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-启用，0-停用',
    created_at   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_college_code (college_code),
    UNIQUE KEY uk_college_name (college_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='学院表';

-- =============================================================================
-- 3. 教师信息表
-- =============================================================================
CREATE TABLE teacher (
    id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '教师ID（主键）',
    user_id    BIGINT UNSIGNED NOT NULL                COMMENT '用户ID（关联 sys_user.id）',
    teacher_no VARCHAR(20)     NOT NULL                COMMENT '教师工号',
    college_id BIGINT UNSIGNED NOT NULL                COMMENT '所属学院ID（关联 college.id）',
    title      VARCHAR(30)     DEFAULT NULL            COMMENT '职称：助教 / 讲师 / 副教授 / 教授',
    hire_date  DATE            DEFAULT NULL            COMMENT '入职日期',
    status     TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-在职，0-离职',
    created_at DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_teacher_no (teacher_no),
    UNIQUE KEY uk_teacher_user (user_id),
    KEY idx_teacher_college (college_id),
    CONSTRAINT fk_teacher_user    FOREIGN KEY (user_id)    REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_teacher_college FOREIGN KEY (college_id) REFERENCES college (id)  ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='教师信息表';

-- =============================================================================
-- 4. 专业表
-- =============================================================================
CREATE TABLE major (
    id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '专业ID（主键）',
    major_code VARCHAR(20)     NOT NULL                COMMENT '专业代码（如 080901）',
    major_name VARCHAR(100)    NOT NULL                COMMENT '专业名称',
    college_id BIGINT UNSIGNED NOT NULL                COMMENT '所属学院ID（关联 college.id）',
    duration   TINYINT UNSIGNED NOT NULL DEFAULT 4     COMMENT '学制（年）',
    status     TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-启用，0-停用',
    created_at DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_major_code (major_code),
    KEY idx_major_college (college_id),
    CONSTRAINT fk_major_college FOREIGN KEY (college_id) REFERENCES college (id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='专业表';

-- =============================================================================
-- 5. 行政班级表
-- =============================================================================
CREATE TABLE class_info (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '班级ID（主键）',
    class_code      VARCHAR(30)     NOT NULL                COMMENT '班级编号（如 CS202301）',
    class_name      VARCHAR(100)    NOT NULL                COMMENT '班级名称（如 计算机科学与技术2023级1班）',
    major_id        BIGINT UNSIGNED NOT NULL                COMMENT '所属专业ID（关联 major.id）',
    grade_year      SMALLINT UNSIGNED NOT NULL              COMMENT '年级（入学年份，如 2023）',
    class_no        TINYINT UNSIGNED NOT NULL DEFAULT 1     COMMENT '班级序号',
    head_teacher_id BIGINT UNSIGNED DEFAULT NULL            COMMENT '班主任/辅导员ID（关联 teacher.id）',
    status          TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-在读，0-已毕业/停用',
    remark          VARCHAR(255)    DEFAULT NULL            COMMENT '备注',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_class_code (class_code),
    UNIQUE KEY uk_class_major_grade_no (major_id, grade_year, class_no),
    KEY idx_class_head_teacher (head_teacher_id),
    CONSTRAINT fk_class_major        FOREIGN KEY (major_id)        REFERENCES major (id)   ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_class_head_teacher FOREIGN KEY (head_teacher_id) REFERENCES teacher (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='行政班级表';

-- =============================================================================
-- 6. 学生信息表
-- =============================================================================
CREATE TABLE student (
    id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '学生ID（主键）',
    user_id     BIGINT UNSIGNED NOT NULL                COMMENT '用户ID（关联 sys_user.id）',
    student_no  VARCHAR(20)     NOT NULL                COMMENT '学号',
    class_id    BIGINT UNSIGNED NOT NULL                COMMENT '所属行政班级ID（关联 class_info.id）',
    enroll_year SMALLINT UNSIGNED NOT NULL              COMMENT '入学年份',
    status      TINYINT         NOT NULL DEFAULT 1      COMMENT '学籍状态：1-在读，2-休学，3-退学，4-毕业',
    created_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_student_no (student_no),
    UNIQUE KEY uk_student_user (user_id),
    KEY idx_student_class (class_id),
    CONSTRAINT fk_student_user  FOREIGN KEY (user_id)  REFERENCES sys_user (id)   ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_student_class FOREIGN KEY (class_id) REFERENCES class_info (id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='学生信息表';

-- =============================================================================
-- 7. 学期表（学年 / 学期）
-- =============================================================================
CREATE TABLE semester (
    id            BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '学期ID（主键）',
    semester_code VARCHAR(20)     NOT NULL                COMMENT '学期编码（如 2025-2026-1）',
    academic_year VARCHAR(20)     NOT NULL                COMMENT '学年（如 2025-2026）',
    term          TINYINT         NOT NULL                COMMENT '学期：1-第一学期，2-第二学期',
    semester_name VARCHAR(50)     NOT NULL                COMMENT '学期名称（如 2025-2026学年第一学期）',
    start_date    DATE            NOT NULL                COMMENT '学期开始日期',
    end_date      DATE            NOT NULL                COMMENT '学期结束日期',
    is_current    TINYINT         NOT NULL DEFAULT 0      COMMENT '是否当前学期：1-是，0-否（同一时间仅一个当前学期，由业务层保证）',
    created_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_semester_code (semester_code),
    UNIQUE KEY uk_semester_year_term (academic_year, term),
    CONSTRAINT ck_semester_term CHECK (term IN (1, 2)),
    CONSTRAINT ck_semester_date CHECK (end_date > start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='学期表（学年 / 学期 / 起止日期 / 当前学期标识）';

-- =============================================================================
-- 8. 课程表
-- =============================================================================
CREATE TABLE course (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '课程ID（主键）',
    course_code     VARCHAR(20)     NOT NULL                COMMENT '课程编号',
    course_name     VARCHAR(100)    NOT NULL                COMMENT '课程名称',
    college_id      BIGINT UNSIGNED NOT NULL                COMMENT '开课学院ID（关联 college.id）',
    course_type     TINYINT         NOT NULL DEFAULT 1      COMMENT '课程性质：1-必修，2-选修',
    credit          DECIMAL(3,1)    NOT NULL                COMMENT '学分（如 3.0）',
    total_hours     INT UNSIGNED    NOT NULL DEFAULT 0      COMMENT '总学时',
    assessment_type TINYINT         NOT NULL DEFAULT 1      COMMENT '考核方式：1-考试，2-考查',
    description     VARCHAR(500)    DEFAULT NULL            COMMENT '课程简介',
    status          TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-启用，0-停用',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_course_code (course_code),
    KEY idx_course_college (college_id),
    KEY idx_course_name (course_name),
    CONSTRAINT fk_course_college FOREIGN KEY (college_id) REFERENCES college (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_course_credit CHECK (credit > 0 AND credit <= 30)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='课程表';

-- =============================================================================
-- 9. 教学班表（课程 + 教师 + 学期 的开课记录）
-- =============================================================================
CREATE TABLE teaching_class (
    id                  BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '教学班ID（主键）',
    teaching_class_code VARCHAR(30)     NOT NULL                COMMENT '教学班编号（如 TC-2025-2026-1-0001）',
    teaching_class_name VARCHAR(100)    NOT NULL                COMMENT '教学班名称（如 大学英语A-2025级1班）',
    course_id           BIGINT UNSIGNED NOT NULL                COMMENT '课程ID（关联 course.id）',
    teacher_id          BIGINT UNSIGNED NOT NULL                COMMENT '授课教师ID（关联 teacher.id）',
    semester_id         BIGINT UNSIGNED NOT NULL                COMMENT '开课学期ID（关联 semester.id）',
    academic_year       VARCHAR(20)     NOT NULL                COMMENT '学年（冗余字段，与学期表保持一致，便于查询统计）',
    term                TINYINT         NOT NULL                COMMENT '学期：1-第一学期，2-第二学期（冗余字段，与学期表保持一致）',
    capacity            INT UNSIGNED    NOT NULL DEFAULT 60     COMMENT '教学班容量（选课人数上限）',
    class_time          VARCHAR(100)    DEFAULT NULL            COMMENT '上课时间与地点（如 周一 1-2节 教A101）',
    status              TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1-正常，0-停用',
    remark              VARCHAR(255)    DEFAULT NULL            COMMENT '备注',
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_tc_code (teaching_class_code),
    KEY idx_tc_course (course_id),
    KEY idx_tc_teacher (teacher_id),
    KEY idx_tc_semester (semester_id),
    KEY idx_tc_year_term (academic_year, term),
    CONSTRAINT fk_tc_course   FOREIGN KEY (course_id)   REFERENCES course (id)   ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tc_teacher  FOREIGN KEY (teacher_id)  REFERENCES teacher (id)  ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tc_semester FOREIGN KEY (semester_id) REFERENCES semester (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_tc_capacity CHECK (capacity > 0),
    CONSTRAINT ck_tc_term CHECK (term IN (1, 2))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='教学班表（课程 + 教师 + 学期 的开课记录）';

-- =============================================================================
-- 10. 教学班授课对象表（教学班面向的行政班级）
-- =============================================================================
CREATE TABLE teaching_class_class (
    teaching_class_id BIGINT UNSIGNED NOT NULL                COMMENT '教学班ID（关联 teaching_class.id）',
    class_id          BIGINT UNSIGNED NOT NULL                COMMENT '行政班级ID（关联 class_info.id）',
    created_at        DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '关联创建时间',
    PRIMARY KEY (teaching_class_id, class_id),
    KEY idx_tcc_class (class_id),
    CONSTRAINT fk_tcc_tc    FOREIGN KEY (teaching_class_id) REFERENCES teaching_class (id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_tcc_class FOREIGN KEY (class_id)          REFERENCES class_info (id)     ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='教学班授课对象表（教学班面向的行政班级，用于批量选课与按班级管理）';

-- =============================================================================
-- 11. 选课表（学生 - 教学班 选课记录）
-- =============================================================================
CREATE TABLE enrollment (
    id                BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '选课ID（主键）',
    teaching_class_id BIGINT UNSIGNED NOT NULL                COMMENT '教学班ID（关联 teaching_class.id）',
    student_id        BIGINT UNSIGNED NOT NULL                COMMENT '学生ID（关联 student.id）',
    enroll_time       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '选课时间',
    is_retake         TINYINT         NOT NULL DEFAULT 0      COMMENT '是否重修：1-是，0-否',
    status            TINYINT         NOT NULL DEFAULT 1      COMMENT '选课状态：1-已选，0-已退选',
    created_at        DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at        DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_enrollment_tc_student (teaching_class_id, student_id),
    KEY idx_enrollment_student (student_id),
    CONSTRAINT fk_enrollment_tc      FOREIGN KEY (teaching_class_id) REFERENCES teaching_class (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_enrollment_student FOREIGN KEY (student_id)        REFERENCES student (id)        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='选课表（学生 - 教学班 选课记录）';

-- =============================================================================
-- 12. 成绩表（平时成绩、期末成绩、总评成绩、录入教师、审核状态）
-- =============================================================================
CREATE TABLE grade (
    id                BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '成绩ID（主键）',
    teaching_class_id BIGINT UNSIGNED NOT NULL                COMMENT '教学班ID（关联 teaching_class.id）',
    student_id        BIGINT UNSIGNED NOT NULL                COMMENT '学生ID（关联 student.id）',
    usual_score       DECIMAL(5,2)    DEFAULT NULL            COMMENT '平时成绩（0-100）',
    final_score       DECIMAL(5,2)    DEFAULT NULL            COMMENT '期末成绩（0-100）',
    total_score       DECIMAL(5,2)    DEFAULT NULL            COMMENT '总评成绩（0-100，按平时/期末权重自动计算）',
    entry_teacher_id  BIGINT UNSIGNED DEFAULT NULL            COMMENT '录入教师用户ID（关联 sys_user.id，角色为 TEACHER；首次录入时写入）',
    entered_at        DATETIME        DEFAULT NULL            COMMENT '成绩最后录入/修改时间',
    audit_status      TINYINT         NOT NULL DEFAULT 0      COMMENT '审核状态：0-未提交（草稿），1-待审核，2-已通过，3-已驳回',
    auditor_id        BIGINT UNSIGNED DEFAULT NULL            COMMENT '审核人用户ID（关联 sys_user.id，教师或管理员）',
    audited_at        DATETIME        DEFAULT NULL            COMMENT '审核时间',
    audit_remark      VARCHAR(255)    DEFAULT NULL            COMMENT '审核意见（驳回原因等）',
    remark            VARCHAR(255)    DEFAULT NULL            COMMENT '成绩备注（缓考、缺考、作弊等）',
    created_at        DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at        DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_grade_tc_student (teaching_class_id, student_id),
    KEY idx_grade_student (student_id),
    KEY idx_grade_audit_status (audit_status),
    KEY idx_grade_entry_teacher (entry_teacher_id),
    KEY idx_grade_auditor (auditor_id),
    CONSTRAINT fk_grade_tc            FOREIGN KEY (teaching_class_id) REFERENCES teaching_class (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_grade_student       FOREIGN KEY (student_id)        REFERENCES student (id)        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_grade_entry_teacher FOREIGN KEY (entry_teacher_id)  REFERENCES sys_user (id)       ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_grade_auditor       FOREIGN KEY (auditor_id)        REFERENCES sys_user (id)       ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_grade_usual CHECK (usual_score IS NULL OR (usual_score >= 0 AND usual_score <= 100)),
    CONSTRAINT ck_grade_final CHECK (final_score IS NULL OR (final_score >= 0 AND final_score <= 100)),
    CONSTRAINT ck_grade_total CHECK (total_score IS NULL OR (total_score >= 0 AND total_score <= 100)),
    CONSTRAINT ck_grade_audit_status CHECK (audit_status IN (0, 1, 2, 3))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='成绩表（平时成绩、期末成绩、总评成绩、录入教师、审核状态）';
