package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 学生成绩单行数据（仅包含审核通过的课程成绩）。
 */
@Data
public class StudentTranscriptVO {

    private Long gradeId;

    private Long semesterId;
    private String semesterCode;
    private String semesterName;
    private String academicYear;
    private Integer term;

    private Long courseId;
    private String courseCode;
    private String courseName;
    private BigDecimal credit;
    /** 课程性质：1-必修，2-选修 */
    private Integer courseType;

    private Long teachingClassId;
    private String teachingClassName;
    private String teacherName;

    private BigDecimal usualScore;
    private BigDecimal finalScore;
    private BigDecimal totalScore;
    /** 绩点（服务层根据总评成绩计算） */
    private BigDecimal gradePoint;

    /** 成绩备注（补考、重修等） */
    private String remark;
    /** 是否重修：1-是，0-否 */
    private Integer isRetake;
}
