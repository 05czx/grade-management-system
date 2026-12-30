package com.university.grade.controller;

import com.university.grade.common.Result;
import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.security.LoginUser;
import com.university.grade.service.TeacherGradeService;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeacherTeachingClassVO;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 教师端成绩管理接口（仅 TEACHER 角色可访问）。
 */
@RestController
@RequestMapping("/api/teacher")
@PreAuthorize("hasRole('TEACHER')")
@RequiredArgsConstructor
public class TeacherGradeController {

    private final TeacherGradeService teacherGradeService;

    /**
     * 查询本人所授教学班列表，可按学期筛选。
     */
    @GetMapping("/teaching-classes")
    public Result<List<TeacherTeachingClassVO>> listTeachingClasses(
            @AuthenticationPrincipal LoginUser loginUser,
            @RequestParam(required = false) Long semesterId) {
        return Result.success(teacherGradeService.listMyTeachingClasses(loginUser.getId(), semesterId));
    }

    /**
     * 查询教学班的学生名单及成绩（未录入成绩的学生成绩字段为空）。
     */
    @GetMapping("/teaching-classes/{teachingClassId}/students")
    public Result<List<TeacherGradeStudentVO>> listStudents(
            @AuthenticationPrincipal LoginUser loginUser,
            @PathVariable Long teachingClassId) {
        return Result.success(teacherGradeService.listStudents(loginUser.getId(), teachingClassId));
    }

    /**
     * 批量录入 / 修改平时成绩与期末成绩，自动计算总评（平时40% + 期末60%）。
     */
    @PostMapping("/grades/save")
    public Result<Void> saveGrades(@AuthenticationPrincipal LoginUser loginUser,
                                   @Valid @RequestBody GradeSaveRequest request) {
        teacherGradeService.saveGrades(loginUser.getId(), request);
        return Result.success("成绩保存成功", null);
    }

    /**
     * 提交教学班全部草稿 / 已驳回成绩进入待审核状态。
     */
    @PostMapping("/grades/submit")
    public Result<Void> submitForAudit(@AuthenticationPrincipal LoginUser loginUser,
                                       @Valid @RequestBody GradeSubmitRequest request) {
        teacherGradeService.submitForAudit(loginUser.getId(), request);
        return Result.success("成绩已提交审核", null);
    }
}
