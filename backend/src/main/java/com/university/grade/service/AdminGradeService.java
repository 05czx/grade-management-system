package com.university.grade.service;

import com.university.grade.common.PageResult;
import com.university.grade.dto.GradeAuditRequest;
import com.university.grade.dto.GradeQuery;
import com.university.grade.vo.GradePageVO;
import com.university.grade.vo.GradeStatisticsVO;

import java.util.Map;

/**
 * 管理员端成绩管理服务。
 */
public interface AdminGradeService {

    /**
     * 多条件分页查询成绩（专业 / 班级 / 课程 / 学期 / 教学班 / 审核状态 / 学号姓名关键字）。
     */
    PageResult<GradePageVO> pageGrades(GradeQuery query);

    /**
     * 批量审核成绩：通过（APPROVE）或驳回（REJECT）。
     */
    void auditGrades(Long adminUserId, GradeAuditRequest request);

    /**
     * 成绩统计（基于审核通过的成绩）：总览指标、分数段分布与按教学班汇总。
     */
    GradeStatisticsVO statistics(GradeQuery query);

    /**
     * 导出成绩明细 CSV（UTF-8 带 BOM，可用 Excel 直接打开）。
     */
    byte[] exportGradesCsv(GradeQuery query);

    /**
     * 导出成绩统计 CSV（按教学班汇总，UTF-8 带 BOM）。
     */
    byte[] exportStatisticsCsv(GradeQuery query);

    /**
     * 成绩查询页面筛选项：专业、班级、课程、学期。
     */
    Map<String, Object> getFilterOptions();
}
