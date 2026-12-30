package com.university.grade.service;

import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeacherTeachingClassVO;

import java.util.List;

/**
 * 教师端成绩管理服务。
 */
public interface TeacherGradeService {

    /**
     * 查询当前教师所授教学班列表（可按学期筛选）。
     */
    List<TeacherTeachingClassVO> listMyTeachingClasses(Long userId, Long semesterId);

    /**
     * 查询教学班学生名单及已有成绩（未录入成绩的学生返回空成绩字段）。
     */
    List<TeacherGradeStudentVO> listStudents(Long userId, Long teachingClassId);

    /**
     * 批量录入 / 修改平时与期末成绩，自动计算总评（平时40% + 期末60%），状态置为未提交（草稿）。
     */
    void saveGrades(Long userId, GradeSaveRequest request);

    /**
     * 提交教学班全部草稿 / 被驳回的成绩进入待审核状态。
     */
    void submitForAudit(Long userId, GradeSubmitRequest request);
}
