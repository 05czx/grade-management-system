package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 教师所授教学班列表项（含选课与审核进度统计）。
 */
@Data
public class TeacherTeachingClassVO {

    private Long teachingClassId;
    private String teachingClassCode;
    private String teachingClassName;
    private Long courseId;
    private String courseCode;
    private String courseName;
    private BigDecimal credit;
    private Long semesterId;
    private String semesterCode;
    private String semesterName;
    private String academicYear;
    private Integer term;
    private String classTime;
    private Integer capacity;
    private Integer status;

    /** 选课人数（enrollment.status = 1） */
    private Long studentCount;
    /** 已录入成绩的学生数 */
    private Long gradedCount;
    /** 待审核条数 */
    private Long pendingCount;
    /** 已通过条数 */
    private Long approvedCount;
    /** 已驳回条数 */
    private Long rejectedCount;
}
