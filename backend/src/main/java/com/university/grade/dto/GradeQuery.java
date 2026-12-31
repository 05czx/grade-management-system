package com.university.grade.dto;

import lombok.Data;

/**
 * 管理员成绩查询条件（支持分页与多条件筛选）。
 */
@Data
public class GradeQuery {

    /** 页码，从 1 开始 */
    private Integer pageNum = 1;

    /** 每页条数，最大 100 */
    private Integer pageSize = 10;

    /** 专业 ID */
    private Long majorId;

    /** 行政班级 ID */
    private Long classId;

    /** 课程 ID */
    private Long courseId;

    /** 学期 ID */
    private Long semesterId;

    /** 教学班 ID */
    private Long teachingClassId;

    /** 审核状态：0-未提交，1-待审核，2-已通过，3-已驳回 */
    private Integer auditStatus;

    /**
     * 成绩类型筛选：
     * normal-正常，makeup-补考，retake-重修，deferred-缓考，absent-缺考；为空表示全部。
     */
    private String gradeType;

    /** 关键字：学号或姓名 */
    private String keyword;
}
