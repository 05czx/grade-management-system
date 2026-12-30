package com.university.grade.dto;

import jakarta.validation.constraints.NotNull;

/**
 * 教师提交成绩审核请求。
 */
public record GradeSubmitRequest(
        @NotNull(message = "教学班ID不能为空") Long teachingClassId) {
}
