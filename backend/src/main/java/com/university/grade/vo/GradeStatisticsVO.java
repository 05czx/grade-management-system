package com.university.grade.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

/**
 * 管理员成绩统计结果（基于审核通过的成绩，按所选条件筛选）。
 */
@Data
public class GradeStatisticsVO {

    private Long totalCount;
    private BigDecimal averageScore;
    private BigDecimal maxScore;
    private BigDecimal minScore;

    /** 分数段人数：优秀 >=90、良好 80-89、中等 70-79、及格 60-69、不及格 <60 */
    private Long excellentCount;
    private Long goodCount;
    private Long mediumCount;
    private Long passCount;
    private Long failCount;

    /** 及格率（总评 >= 60 的占比，%） */
    private BigDecimal passingRate;
    /** 优秀率（总评 >= 90 的占比，%） */
    private BigDecimal excellentRate;

    /** 五个分数段的分布 */
    private List<DistributionItem> distribution;

    /** 按教学班汇总的统计 */
    private List<TeachingClassStatisticsVO> byTeachingClass;
}
