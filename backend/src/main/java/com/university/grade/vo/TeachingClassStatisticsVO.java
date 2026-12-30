package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 按教学班汇总的成绩统计（用于管理员统计与统计报表导出）。
 */
@Data
public class TeachingClassStatisticsVO {

    private Long teachingClassId;
    private String teachingClassCode;
    private String teachingClassName;
    private String courseName;
    private BigDecimal credit;
    private String teacherName;
    private String semesterName;
    private String academicYear;
    private Integer term;

    private Long totalCount;
    private BigDecimal averageScore;
    private BigDecimal maxScore;
    private BigDecimal minScore;

    private Long excellentCount;
    private Long goodCount;
    private Long mediumCount;
    private Long passCount;
    private Long failCount;

    /** 及格率（%） */
    private BigDecimal passingRate;
    /** 优秀率（%） */
    private BigDecimal excellentRate;
}
