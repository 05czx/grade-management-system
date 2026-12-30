package com.university.grade.controller;

import com.university.grade.common.Result;
import com.university.grade.security.LoginUser;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * RBAC 权限验证示例接口：演示方法级权限（@PreAuthorize）与数据归属校验。
 * <p>后续成绩模块沿用相同的注解写法：</p>
 * <ul>
 *   <li>成绩录入：@PreAuthorize("hasRole('TEACHER')")</li>
 *   <li>成绩审核：@PreAuthorize("hasRole('ADMIN')")</li>
 *   <li>学生查询本人成绩：@PreAuthorize("hasRole('STUDENT') and #userId == principal.id")</li>
 * </ul>
 */
@RestController
@RequestMapping("/api/rbac-demo")
public class RbacDemoController {

    /** 仅管理员可访问：模拟“管理员审核成绩”权限。 */
    @GetMapping("/admin/audit")
    @PreAuthorize("hasRole('ADMIN')")
    public Result<Map<String, Object>> adminAuditDemo(@AuthenticationPrincipal LoginUser loginUser) {
        return Result.success(Map.of(
                "message", "管理员权限验证通过（成绩审核权限示例）",
                "operator", loginUser.getUsername(),
                "role", loginUser.getRole()));
    }

    /** 仅教师可访问：模拟“教师录入成绩”权限。 */
    @GetMapping("/teacher/entry")
    @PreAuthorize("hasRole('TEACHER')")
    public Result<Map<String, Object>> teacherEntryDemo(@AuthenticationPrincipal LoginUser loginUser) {
        return Result.success(Map.of(
                "message", "教师权限验证通过（成绩录入权限示例）",
                "operator", loginUser.getUsername(),
                "role", loginUser.getRole()));
    }

    /**
     * 仅学生本人可访问：模拟“学生只能查询自己的成绩”。
     * 路径参数 userId 为当前登录用户 ID（sys_user.id），与 principal.id 不一致时返回 403。
     */
    @GetMapping("/student/grades/{userId}")
    @PreAuthorize("hasRole('STUDENT') and #userId == principal.id")
    public Result<Map<String, Object>> studentOwnGradesDemo(@PathVariable Long userId,
                                                            @AuthenticationPrincipal LoginUser loginUser) {
        return Result.success(Map.of(
                "message", "学生本人成绩查询权限验证通过",
                "studentUserId", loginUser.getId(),
                "role", loginUser.getRole()));
    }
}
