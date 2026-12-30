package com.university.grade.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/**
 * 修改用户基本信息请求（账号与角色不可修改）。
 */
public record UserUpdateRequest(
        @NotBlank(message = "姓名不能为空")
        @Size(max = 50, message = "姓名不能超过50个字符")
        String realName,

        Integer gender,

        @Size(max = 20, message = "手机号不能超过20个字符")
        String phone,

        @Size(max = 100, message = "邮箱不能超过100个字符")
        String email,

        /** 账号状态：1-启用，0-禁用；为空则保持不变 */
        Integer status) {
}
