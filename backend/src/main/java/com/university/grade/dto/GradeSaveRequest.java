package com.university.grade.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.util.List;

/**
 * 教师批量录入/修改成绩请求。
 * <p>
 * 支持正常成绩、补考成绩、重修成绩的录入与修改：
 * <ul>
 *   <li>正常 / 重修：平时成绩与期末成绩均必填，总评 = 平时×40% + 期末×60%；</li>
 *   <li>备注为“补考”：平时成绩可为空，只需填写期末成绩（即补考成绩），总评 = 补考成绩；</li>
 *   <li>isRetake 用于修改选课的“是否重修”标记（1-是，0-否），为空时保持不变；</li>
 *   <li>remark 为成绩备注（如 补考、重修、缓考、缺考、作弊 等），为空时表示正常。</li>
 * </ul>
 */
public record GradeSaveRequest(
        @NotNull(message = "教学班ID不能为空") Long teachingClassId,
        @NotEmpty(message = "成绩列表不能为空") List<@Valid GradeItem> grades) {

    /**
     * 单个学生的成绩与类型信息。
     */
    public record GradeItem(
            @NotNull(message = "学生ID不能为空") Long studentId,
            @DecimalMin(value = "0", message = "平时成绩不能小于0")
            @DecimalMax(value = "100", message = "平时成绩不能大于100") BigDecimal usualScore,
            @NotNull(message = "期末成绩不能为空")
            @DecimalMin(value = "0", message = "期末成绩不能小于0")
            @DecimalMax(value = "100", message = "期末成绩不能大于100") BigDecimal finalScore,
            @Size(max = 50, message = "成绩备注长度不能超过50") String remark,
            @Min(value = 0, message = "修读类型不合法（0-正常，1-重修）")
            @Max(value = 1, message = "修读类型不合法（0-正常，1-重修）") Integer isRetake) {
    }
}
