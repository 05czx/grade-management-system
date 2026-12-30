package com.university.grade.utils;

import com.university.grade.vo.DistributionItem;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;

/**
 * 成绩相关计算工具。
 */
public final class GradeUtils {

    /** 平时成绩权重 40% */
    public static final BigDecimal USUAL_WEIGHT = new BigDecimal("0.4");
    /** 期末成绩权重 60% */
    public static final BigDecimal FINAL_WEIGHT = new BigDecimal("0.6");

    private static final BigDecimal HUNDRED = new BigDecimal("100");

    private GradeUtils() {
    }

    /**
     * 总评成绩 = 平时成绩 × 40% + 期末成绩 × 60%，四舍五入保留两位小数。
     */
    public static BigDecimal calcTotal(BigDecimal usualScore, BigDecimal finalScore) {
        if (usualScore == null || finalScore == null) {
            return null;
        }
        return usualScore.multiply(USUAL_WEIGHT)
                .add(finalScore.multiply(FINAL_WEIGHT))
                .setScale(2, RoundingMode.HALF_UP);
    }

    /**
     * 百分制总评成绩 → 4.0 制绩点。
     * <pre>
     * 90-100 → 4.0   85-89.99 → 3.7   82-84.99 → 3.3   78-81.99 → 3.0
     * 75-77.99 → 2.7  72-74.99 → 2.3   68-71.99 → 2.0   64-67.99 → 1.5
     * 60-63.99 → 1.0  &lt;60 → 0
     * </pre>
     */
    public static BigDecimal toGradePoint(BigDecimal score) {
        if (score == null) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        BigDecimal s = score.setScale(2, RoundingMode.HALF_UP);
        String point;
        if (s.compareTo(new BigDecimal("90")) >= 0) {
            point = "4.0";
        } else if (s.compareTo(new BigDecimal("85")) >= 0) {
            point = "3.7";
        } else if (s.compareTo(new BigDecimal("82")) >= 0) {
            point = "3.3";
        } else if (s.compareTo(new BigDecimal("78")) >= 0) {
            point = "3.0";
        } else if (s.compareTo(new BigDecimal("75")) >= 0) {
            point = "2.7";
        } else if (s.compareTo(new BigDecimal("72")) >= 0) {
            point = "2.3";
        } else if (s.compareTo(new BigDecimal("68")) >= 0) {
            point = "2.0";
        } else if (s.compareTo(new BigDecimal("64")) >= 0) {
            point = "1.5";
        } else if (s.compareTo(new BigDecimal("60")) >= 0) {
            point = "1.0";
        } else {
            point = "0";
        }
        return new BigDecimal(point).setScale(2, RoundingMode.HALF_UP);
    }

    /**
     * 根据五个分数段人数构造成绩分布（优秀/良好/中等/及格/不及格）。
     */
    public static List<DistributionItem> buildDistribution(long excellent, long good, long medium, long pass, long fail) {
        long total = excellent + good + medium + pass + fail;
        return List.of(
                band("90-100", "优秀", excellent, total),
                band("80-89", "良好", good, total),
                band("70-79", "中等", medium, total),
                band("60-69", "及格", pass, total),
                band("0-59", "不及格", fail, total));
    }

    private static DistributionItem band(String range, String label, long count, long total) {
        BigDecimal percent = total == 0
                ? BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP)
                : BigDecimal.valueOf(count).multiply(HUNDRED)
                        .divide(BigDecimal.valueOf(total), 2, RoundingMode.HALF_UP);
        return new DistributionItem(range, label, count, percent);
    }
}
