package com.university.grade.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;

import java.util.List;

/**
 * 管理员审核成绩请求（支持批量审核）。
 *
 * @param gradeIds 成绩记录 ID 列表
 * @param action   APPROVE-通过，REJECT-驳回
 * @param remark   审核意见（驳回时必填）
 */
public record GradeAuditRequest(
        @NotEmpty(message = "请选择要审核的成绩") List<@NotNull(message = "成绩ID不能为空") Long> gradeIds,
        @NotBlank(message = "审核动作不能为空") String action,
        String remark) {
}
