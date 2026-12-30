package com.university.grade.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.university.grade.common.exception.BusinessException;
import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.entity.Enrollment;
import com.university.grade.entity.Grade;
import com.university.grade.entity.Teacher;
import com.university.grade.entity.TeachingClass;
import com.university.grade.mapper.EnrollmentMapper;
import com.university.grade.mapper.GradeMapper;
import com.university.grade.mapper.TeacherMapper;
import com.university.grade.mapper.TeachingClassMapper;
import com.university.grade.service.TeacherGradeService;
import com.university.grade.utils.GradeUtils;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeacherTeachingClassVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 教师端成绩管理实现。
 * <ul>
 *   <li>校验教学班归属：教师只能操作本人授课的教学班；</li>
 *   <li>成绩录入：自动计算总评 = 平时×40% + 期末×60%，保存后状态为未提交（0）；</li>
 *   <li>已审核通过（2）的成绩不允许修改；待审核（1）或已驳回（3）的成绩修改后回到草稿状态；</li>
 *   <li>提交审核：要求全部选课学生均已录入成绩，草稿 / 被驳回的记录全部置为待审核（1）。</li>
 * </ul>
 */
@Service
@RequiredArgsConstructor
public class TeacherGradeServiceImpl implements TeacherGradeService {

    private final TeacherMapper teacherMapper;
    private final TeachingClassMapper teachingClassMapper;
    private final EnrollmentMapper enrollmentMapper;
    private final GradeMapper gradeMapper;

    @Override
    public List<TeacherTeachingClassVO> listMyTeachingClasses(Long userId, Long semesterId) {
        Teacher teacher = requireTeacher(userId);
        return teachingClassMapper.selectTeacherTeachingClasses(teacher.getId(), semesterId);
    }

    @Override
    public List<TeacherGradeStudentVO> listStudents(Long userId, Long teachingClassId) {
        TeachingClass teachingClass = requireOwnedClass(userId, teachingClassId);
        return gradeMapper.selectStudentsByTeachingClass(teachingClass.getId());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void saveGrades(Long userId, GradeSaveRequest request) {
        TeachingClass teachingClass = requireOwnedClass(userId, request.teachingClassId());

        List<Enrollment> enrollments = enrollmentMapper.selectList(Wrappers.<Enrollment>lambdaQuery()
                .eq(Enrollment::getTeachingClassId, teachingClass.getId())
                .eq(Enrollment::getStatus, 1));
        Map<Long, Enrollment> enrollmentMap = enrollments.stream()
                .collect(Collectors.toMap(Enrollment::getStudentId, Function.identity()));

        Set<Long> studentIds = new HashSet<>();
        for (GradeSaveRequest.GradeItem item : request.grades()) {
            if (!studentIds.add(item.studentId())) {
                throw new BusinessException("成绩列表中包含重复的学生ID: " + item.studentId());
            }
            if (!enrollmentMap.containsKey(item.studentId())) {
                throw new BusinessException("学生（ID=" + item.studentId() + "）不在该教学班中");
            }
        }

        List<Grade> existingGrades = gradeMapper.selectList(Wrappers.<Grade>lambdaQuery()
                .eq(Grade::getTeachingClassId, teachingClass.getId()));
        Map<Long, Grade> gradeMap = existingGrades.stream()
                .collect(Collectors.toMap(Grade::getStudentId, Function.identity(), (a, b) -> a));

        // 先整体校验，再写入，避免部分成功
        for (GradeSaveRequest.GradeItem item : request.grades()) {
            Grade existing = gradeMap.get(item.studentId());
            if (existing != null && Integer.valueOf(2).equals(existing.getAuditStatus())) {
                throw new BusinessException("存在已审核通过的成绩，不能修改（学生ID=" + item.studentId() + "）");
            }
        }

        LocalDateTime now = LocalDateTime.now();
        for (GradeSaveRequest.GradeItem item : request.grades()) {
            BigDecimal total = GradeUtils.calcTotal(item.usualScore(), item.finalScore());
            Grade existing = gradeMap.get(item.studentId());
            if (existing == null) {
                Grade grade = new Grade();
                grade.setTeachingClassId(teachingClass.getId());
                grade.setStudentId(item.studentId());
                grade.setUsualScore(item.usualScore());
                grade.setFinalScore(item.finalScore());
                grade.setTotalScore(total);
                grade.setEntryTeacherId(userId);
                grade.setEnteredAt(now);
                grade.setAuditStatus(0);
                if (Integer.valueOf(1).equals(enrollmentMap.get(item.studentId()).getIsRetake())) {
                    grade.setRemark("重修");
                }
                gradeMapper.insert(grade);
            } else {
                // 修改后回到草稿状态，并清空之前的审核信息（待重新提交审核）
                gradeMapper.update(null, Wrappers.<Grade>lambdaUpdate()
                        .eq(Grade::getId, existing.getId())
                        .set(Grade::getUsualScore, item.usualScore())
                        .set(Grade::getFinalScore, item.finalScore())
                        .set(Grade::getTotalScore, total)
                        .set(Grade::getEntryTeacherId, userId)
                        .set(Grade::getEnteredAt, now)
                        .set(Grade::getAuditStatus, 0)
                        .set(Grade::getAuditorId, null)
                        .set(Grade::getAuditedAt, null)
                        .set(Grade::getAuditRemark, null));
            }
        }
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void submitForAudit(Long userId, GradeSubmitRequest request) {
        TeachingClass teachingClass = requireOwnedClass(userId, request.teachingClassId());

        List<Enrollment> enrollments = enrollmentMapper.selectList(Wrappers.<Enrollment>lambdaQuery()
                .eq(Enrollment::getTeachingClassId, teachingClass.getId())
                .eq(Enrollment::getStatus, 1));
        if (enrollments.isEmpty()) {
            throw new BusinessException("该教学班暂无选课学生，无法提交审核");
        }

        List<Grade> grades = gradeMapper.selectList(Wrappers.<Grade>lambdaQuery()
                .eq(Grade::getTeachingClassId, teachingClass.getId()));
        Map<Long, Grade> gradeMap = grades.stream()
                .collect(Collectors.toMap(Grade::getStudentId, Function.identity(), (a, b) -> a));

        List<Long> missing = new ArrayList<>();
        for (Enrollment enrollment : enrollments) {
            Grade grade = gradeMap.get(enrollment.getStudentId());
            if (grade == null || grade.getUsualScore() == null
                    || grade.getFinalScore() == null || grade.getTotalScore() == null) {
                missing.add(enrollment.getStudentId());
            }
        }
        if (!missing.isEmpty()) {
            throw new BusinessException("还有 " + missing.size() + " 名学生未录入完整成绩，请先完成成绩录入");
        }

        long toSubmit = grades.stream()
                .filter(g -> g.getAuditStatus() != null && (g.getAuditStatus() == 0 || g.getAuditStatus() == 3))
                .count();
        if (toSubmit == 0) {
            throw new BusinessException("当前没有需要提交审核的成绩（可能已全部通过或正在审核中）");
        }

        // 草稿(0) 与 已驳回(3) 的成绩进入待审核(1)，同时清空旧审核信息
        gradeMapper.update(null, Wrappers.<Grade>lambdaUpdate()
                .eq(Grade::getTeachingClassId, teachingClass.getId())
                .in(Grade::getAuditStatus, 0, 3)
                .set(Grade::getAuditStatus, 1)
                .set(Grade::getAuditorId, null)
                .set(Grade::getAuditedAt, null)
                .set(Grade::getAuditRemark, null));
    }

    /**
     * 根据登录用户 ID 获取在职教师档案。
     */
    private Teacher requireTeacher(Long userId) {
        Teacher teacher = teacherMapper.selectOne(Wrappers.<Teacher>lambdaQuery().eq(Teacher::getUserId, userId));
        if (teacher == null) {
            throw new BusinessException(403, "当前账号未关联教师信息");
        }
        if (!Integer.valueOf(1).equals(teacher.getStatus())) {
            throw new BusinessException(403, "教师档案已停用/离职，无法操作");
        }
        return teacher;
    }

    /**
     * 校验教学班存在且属于当前教师。
     */
    private TeachingClass requireOwnedClass(Long userId, Long teachingClassId) {
        Teacher teacher = requireTeacher(userId);
        TeachingClass teachingClass = teachingClassMapper.selectById(teachingClassId);
        if (teachingClass == null) {
            throw new BusinessException(404, "教学班不存在");
        }
        if (!teachingClass.getTeacherId().equals(teacher.getId())) {
            throw new BusinessException(403, "只能操作本人授课的教学班");
        }
        if (!Integer.valueOf(1).equals(teachingClass.getStatus())) {
            throw new BusinessException(400, "该教学班已停用");
        }
        return teachingClass;
    }
}
