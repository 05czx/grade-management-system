package com.university.grade.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * 行政班级新增 / 修改请求。
 */
public record ClassSaveRequest(
        @NotBlank(message = "班级编号不能为空")
        @Size(max = 30, message = "班级编号不能超过30个字符")
        String classCode,

        @NotBlank(message = "班级名称不能为空")
        @Size(max = 100, message = "班级名称不能超过100个字符")
        String className,

        @NotNull(message = "所属专业不能为空")
        Long majorId,

        @NotNull(message = "年级不能为空")
        @Min(value = 2000, message = "年级不合法")
        @Max(value = 2100, message = "年级不合法")
        Integer gradeYear,

        @NotNull(message = "班级序号不能为空")
        @Min(value = 1, message = "班级序号最小为1")
        Integer classNo,

        /** 班主任 / 辅导员（teacher.id），可为空 */
        Long headTeacherId,

        /** 1-在读，0-已毕业/停用；新增时为空则默认为 1 */
        Integer status,

        @Size(max = 255, message = "备注不能超过255个字符")
        String remark) {
}
