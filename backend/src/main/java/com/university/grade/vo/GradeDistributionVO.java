package com.university.grade.vo;

import java.math.BigDecimal;
import java.util.List;

/**
 * 学生成绩分布（基于审核通过的课程成绩）。
 */
public record GradeDistributionVO(int totalCourses, BigDecimal averageScore, BigDecimal maxScore,
                                  BigDecimal minScore, List<DistributionItem> distribution) {
}
