package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 成绩表：平时成绩、期末成绩、总评成绩、录入教师、审核状态。
 */
@Data
@TableName("grade")
public class Grade {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 教学班 ID（teaching_class.id） */
    private Long teachingClassId;

    /** 学生 ID（student.id） */
    private Long studentId;

    /** 平时成绩（0-100） */
    private BigDecimal usualScore;

    /** 期末成绩（0-100） */
    private BigDecimal finalScore;

    /** 总评成绩（0-100） */
    private BigDecimal totalScore;

    /** 录入教师用户 ID（sys_user.id，角色为 TEACHER） */
    private Long entryTeacherId;

    /** 成绩最后录入/修改时间 */
    private LocalDateTime enteredAt;

    /** 审核状态：0-未提交（草稿），1-待审核，2-已通过，3-已驳回 */
    private Integer auditStatus;

    /** 审核人用户 ID（sys_user.id） */
    private Long auditorId;

    /** 审核时间 */
    private LocalDateTime auditedAt;

    /** 审核意见（驳回原因等） */
    private String auditRemark;

    /** 成绩备注（缓考、缺考、作弊、补考、重修等） */
    private String remark;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
