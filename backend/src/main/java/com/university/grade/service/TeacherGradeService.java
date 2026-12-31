package com.university.grade.service;

import com.university.grade.dto.AddStudentRequest;
import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.vo.StudentOptionVO;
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
     * 批量录入 / 修改平时与期末成绩、成绩备注、重修标记，自动计算总评：
     * 正常/重修 = 平时×40% + 期末×60%，补考 = 补考（期末）成绩；保存后状态置为未提交（草稿）。
     */
    void saveGrades(Long userId, GradeSaveRequest request);

    /**
     * 提交教学班全部草稿 / 被驳回的成绩进入待审核状态。
     */
    void submitForAudit(Long userId, GradeSubmitRequest request);

    /**
     * 查询可添加到指定教学班的学生（在读且尚未选该教学班），支持学号/姓名关键字搜索。
     */
    List<StudentOptionVO> listAvailableStudents(Long userId, Long teachingClassId, String keyword);

    /**
     * 为教学班添加学生（支持正常 / 重修 / 补考）：写入选课记录，并按需建立成绩记录（如补考、重修）。
     */
    void addStudent(Long userId, Long teachingClassId, AddStudentRequest request);

    /**
     * 从教学班移除学生（同时删除未审核通过的草稿/待审核/已驳回成绩）；已审核通过的成绩不允许移除。
     */
    void removeStudent(Long userId, Long teachingClassId, Long studentId);
}
