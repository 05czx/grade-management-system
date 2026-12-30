package com.university.grade.service;

import com.university.grade.vo.GpaVO;
import com.university.grade.vo.GradeDistributionVO;
import com.university.grade.vo.StudentTranscriptVO;

import java.util.List;

/**
 * 学生端成绩服务。
 */
public interface StudentGradeService {

    /**
     * 个人成绩单（仅审核通过的课程成绩），可按学期筛选。
     */
    List<StudentTranscriptVO> transcript(Long userId, Long semesterId);

    /**
     * GPA 计算（4.0 制，按学分加权），包含总 GPA 与各学期 GPA。
     */
    GpaVO gpa(Long userId, Long semesterId);

    /**
     * 成绩分布（优秀 / 良好 / 中等 / 及格 / 不及格）。
     */
    GradeDistributionVO distribution(Long userId, Long semesterId);
}
