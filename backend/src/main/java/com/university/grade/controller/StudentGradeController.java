package com.university.grade.controller;

import com.university.grade.common.Result;
import com.university.grade.security.LoginUser;
import com.university.grade.service.StudentGradeService;
import com.university.grade.vo.GpaVO;
import com.university.grade.vo.GradeDistributionVO;
import com.university.grade.vo.StudentTranscriptVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 学生端成绩接口（仅 STUDENT 角色可访问，且只能查询本人成绩）。
 */
@RestController
@RequestMapping("/api/student")
@PreAuthorize("hasRole('STUDENT')")
@RequiredArgsConstructor
public class StudentGradeController {

    private final StudentGradeService studentGradeService;

    /**
     * 个人成绩单（仅审核通过的课程成绩），可按学期筛选。
     */
    @GetMapping("/grades/transcript")
    public Result<List<StudentTranscriptVO>> transcript(@AuthenticationPrincipal LoginUser loginUser,
                                                        @RequestParam(required = false) Long semesterId) {
        return Result.success(studentGradeService.transcript(loginUser.getId(), semesterId));
    }

    /**
     * GPA 计算：总 GPA（4.0 制，按学分加权）与各学期 GPA。
     */
    @GetMapping("/grades/gpa")
    public Result<GpaVO> gpa(@AuthenticationPrincipal LoginUser loginUser,
                             @RequestParam(required = false) Long semesterId) {
        return Result.success(studentGradeService.gpa(loginUser.getId(), semesterId));
    }

    /**
     * 成绩分布：优秀 / 良好 / 中等 / 及格 / 不及格各分数段人数与占比。
     */
    @GetMapping("/grades/distribution")
    public Result<GradeDistributionVO> distribution(@AuthenticationPrincipal LoginUser loginUser,
                                                    @RequestParam(required = false) Long semesterId) {
        return Result.success(studentGradeService.distribution(loginUser.getId(), semesterId));
    }
}
