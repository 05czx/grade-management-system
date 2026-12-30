package com.university.grade.dto;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;

/**
 * 课程新增 / 修改请求。
 */
public record CourseSaveRequest(
        @NotBlank(message = "课程编号不能为空")
        @Size(max = 20, message = "课程编号不能超过20个字符")
        String courseCode,

        @NotBlank(message = "课程名称不能为空")
        @Size(max = 100, message = "课程名称不能超过100个字符")
        String courseName,

        @NotNull(message = "开课学院不能为空")
        Long collegeId,

        @NotNull(message = "课程性质不能为空")
        Integer courseType,

        @NotNull(message = "学分不能为空")
        @DecimalMin(value = "0.5", message = "学分不能小于0.5")
        @DecimalMax(value = "30", message = "学分不能大于30")
        BigDecimal credit,

        @NotNull(message = "总学时不能为空")
        @Min(value = 0, message = "总学时不能小于0")
        Integer totalHours,

        @NotNull(message = "考核方式不能为空")
        Integer assessmentType,

        @Size(max = 500, message = "课程简介不能超过500个字符")
        String description,

        /** 1-启用，0-停用；新增时为空则默认启用 */
        Integer status) {
}
