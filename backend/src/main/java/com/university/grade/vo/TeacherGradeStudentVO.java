package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;

/**
 * 教学班学生名单 + 成绩（教师成绩录入页面使用）。
 * <p>尚未录入成绩的学生 gradeId、分数与审核状态为 null。</p>
 */
@Data
public class TeacherGradeStudentVO {

    private Long gradeId;
    private Long studentId;
    private String studentNo;
    private String studentName;
    private Long classId;
    private String classCode;
    private String className;
    private BigDecimal usualScore;
    private BigDecimal finalScore;
    private BigDecimal totalScore;
    /** 审核状态：0-未提交，1-待审核，2-已通过，3-已驳回；未录入为 null */
    private Integer auditStatus;
    private String auditRemark;
    /** 成绩备注（补考、重修等） */
    private String remark;
    /** 是否重修：1-是，0-否 */
    private Integer isRetake;
}
