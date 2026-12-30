package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 管理员成绩分页查询 / 成绩导出使用的行数据。
 */
@Data
public class GradePageVO {

    private Long gradeId;

    private Long studentId;
    private String studentNo;
    private String studentName;
    private Long classId;
    private String classCode;
    private String className;
    private Long majorId;
    private String majorName;

    private Long courseId;
    private String courseCode;
    private String courseName;
    private BigDecimal credit;

    private Long teachingClassId;
    private String teachingClassName;
    private String teacherName;

    private Long semesterId;
    private String semesterCode;
    private String semesterName;
    private String academicYear;
    private Integer term;

    private BigDecimal usualScore;
    private BigDecimal finalScore;
    private BigDecimal totalScore;

    /** 是否重修：1-是，0-否 */
    private Integer isRetake;
    /** 审核状态：0-未提交，1-待审核，2-已通过，3-已驳回 */
    private Integer auditStatus;
    private String remark;

    private Long entryTeacherId;
    private String entryTeacherName;
    private LocalDateTime enteredAt;

    private Long auditorId;
    private String auditorName;
    private LocalDateTime auditedAt;
    private String auditRemark;
}
