package com.university.grade.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/**
 * 新增用户请求：同时支持管理员、教师、学生三种角色。
 * <ul>
 *   <li>TEACHER 角色需提供 collegeId（教师所属学院），teacherNo 为空时默认取 username；</li>
 *   <li>STUDENT 角色需提供 classId（所属班级），studentNo 为空时默认取 username，enrollYear 为空时取班级年级。</li>
 * </ul>
 */
public record UserCreateRequest(
        @NotBlank(message = "登录账号不能为空")
        @Size(max = 50, message = "登录账号不能超过50个字符")
        String username,

        /** 密码为空时默认 123456 */
        @Size(max = 50, message = "密码不能超过50个字符")
        String password,

        @NotBlank(message = "姓名不能为空")
        @Size(max = 50, message = "姓名不能超过50个字符")
        String realName,

        @NotBlank(message = "角色不能为空")
        String role,

        /** 性别：0-未知，1-男，2-女 */
        Integer gender,

        @Size(max = 20, message = "手机号不能超过20个字符")
        String phone,

        @Size(max = 100, message = "邮箱不能超过100个字符")
        String email,

        // ---------- 教师档案字段 ----------
        @Size(max = 20, message = "教师工号不能超过20个字符")
        String teacherNo,

        Long collegeId,

        @Size(max = 30, message = "职称不能超过30个字符")
        String title,

        // ---------- 学生档案字段 ----------
        @Size(max = 20, message = "学号不能超过20个字符")
        String studentNo,

        Long classId,

        Integer enrollYear,

        /** 账号状态：1-启用，0-禁用；为空默认启用 */
        Integer status) {
}
