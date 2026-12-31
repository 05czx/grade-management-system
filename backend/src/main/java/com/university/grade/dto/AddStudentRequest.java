package com.university.grade.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * 教师为教学班添加学生（正常 / 重修 / 补考）请求。
 *
 * @param studentId 学生ID
 * @param isRetake  是否重修：1-是，0-否；为空按 0 处理
 * @param remark    成绩备注（如“补考”“重修”）；为空且 isRetake=1 时后端自动记为“重修”
 */
public record AddStudentRequest(
        @NotNull(message = "学生ID不能为空") Long studentId,
        @Min(value = 0, message = "修读类型不合法（0-正常，1-重修）")
        @Max(value = 1, message = "修读类型不合法（0-正常，1-重修）") Integer isRetake,
        @Size(max = 50, message = "成绩备注长度不能超过50") String remark) {
}
