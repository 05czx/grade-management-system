package com.university.grade.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;
import java.util.List;

/**
 * 教师批量录入/修改成绩请求。
 */
public record GradeSaveRequest(
        @NotNull(message = "教学班ID不能为空") Long teachingClassId,
        @NotEmpty(message = "成绩列表不能为空") List<@Valid GradeItem> grades) {

    /**
     * 单个学生的平时成绩与期末成绩。
     */
    public record GradeItem(
            @NotNull(message = "学生ID不能为空") Long studentId,
            @NotNull(message = "平时成绩不能为空")
            @DecimalMin(value = "0", message = "平时成绩不能小于0")
            @DecimalMax(value = "100", message = "平时成绩不能大于100") BigDecimal usualScore,
            @NotNull(message = "期末成绩不能为空")
            @DecimalMin(value = "0", message = "期末成绩不能小于0")
            @DecimalMax(value = "100", message = "期末成绩不能大于100") BigDecimal finalScore) {
    }
}
