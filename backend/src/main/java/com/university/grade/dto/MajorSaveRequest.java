package com.university.grade.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * 专业新增 / 修改请求。
 */
public record MajorSaveRequest(
        @NotBlank(message = "专业代码不能为空")
        @Size(max = 20, message = "专业代码不能超过20个字符")
        String majorCode,

        @NotBlank(message = "专业名称不能为空")
        @Size(max = 100, message = "专业名称不能超过100个字符")
        String majorName,

        @NotNull(message = "所属学院不能为空")
        Long collegeId,

        @NotNull(message = "学制不能为空")
        @Min(value = 1, message = "学制最小为1年")
        @Max(value = 8, message = "学制最大为8年")
        Integer duration,

        /** 1-启用，0-停用；新增时为空则默认启用 */
        Integer status) {
}
