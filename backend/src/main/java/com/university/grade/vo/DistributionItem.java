package com.university.grade.vo;

import java.math.BigDecimal;

/**
 * 成绩分布项。
 *
 * @param range   分数区间，如 90-100
 * @param label   等级名称：优秀 / 良好 / 中等 / 及格 / 不及格
 * @param count   人数
 * @param percent 占比（%）
 */
public record DistributionItem(String range, String label, long count, BigDecimal percent) {
}
