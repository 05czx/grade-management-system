package com.university.grade.dto;

import lombok.Data;

/**
 * 基础数据管理分页查询条件（专业 / 班级 / 课程 / 用户通用）。
 */
@Data
public class BasicQuery {

    private Integer pageNum = 1;
    private Integer pageSize = 10;

    /** 关键字：专业代码/名称、班级编号/名称、课程编号/名称、账号/姓名 */
    private String keyword;

    /** 学院 ID（专业 / 课程筛选） */
    private Long collegeId;

    /** 专业 ID（班级筛选） */
    private Long majorId;

    /** 角色筛选（用户管理）：ADMIN / TEACHER / STUDENT */
    private String role;

    /** 状态筛选：1-启用 / 0-停用 */
    private Integer status;
}
