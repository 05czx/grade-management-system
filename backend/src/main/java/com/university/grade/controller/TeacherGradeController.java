package com.university.grade.controller;

import com.university.grade.common.Result;
import com.university.grade.dto.AddStudentRequest;
import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.security.LoginUser;
import com.university.grade.service.TeacherGradeService;
import com.university.grade.vo.StudentOptionVO;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeacherTeachingClassVO;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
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
     * 查询可添加到教学班的学生（在读且尚未选该教学班），支持学号/姓名关键字搜索。
     */
    @GetMapping("/teaching-classes/{teachingClassId}/available-students")
    public Result<List<StudentOptionVO>> listAvailableStudents(
            @AuthenticationPrincipal LoginUser loginUser,
            @PathVariable Long teachingClassId,
            @RequestParam(required = false) String keyword) {
        return Result.success(teacherGradeService.listAvailableStudents(loginUser.getId(), teachingClassId, keyword));
    }

    /**
     * 为教学班添加学生（支持正常 / 重修 / 补考，补考与重修会自动建立对应成绩记录）。
     */
    @PostMapping("/teaching-classes/{teachingClassId}/students")
    public Result<Void> addStudent(@AuthenticationPrincipal LoginUser loginUser,
                                   @PathVariable Long teachingClassId,
                                   @Valid @RequestBody AddStudentRequest request) {
        teacherGradeService.addStudent(loginUser.getId(), teachingClassId, request);
        return Result.success("已添加学生", null);
    }

    /**
     * 从教学班移除学生（已审核通过的成绩不允许移除）。
     */
    @DeleteMapping("/teaching-classes/{teachingClassId}/students/{studentId}")
    public Result<Void> removeStudent(@AuthenticationPrincipal LoginUser loginUser,
                                      @PathVariable Long teachingClassId,
                                      @PathVariable Long studentId) {
        teacherGradeService.removeStudent(loginUser.getId(), teachingClassId, studentId);
        return Result.success("已移除学生", null);
    }

    /**
     * 批量录入 / 修改成绩（支持补考、重修、备注与重修标记），自动计算总评。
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
