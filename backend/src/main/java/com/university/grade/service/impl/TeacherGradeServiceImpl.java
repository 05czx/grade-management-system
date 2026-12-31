package com.university.grade.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.university.grade.common.exception.BusinessException;
import com.university.grade.dto.AddStudentRequest;
import com.university.grade.dto.GradeSaveRequest;
import com.university.grade.dto.GradeSubmitRequest;
import com.university.grade.entity.Enrollment;
import com.university.grade.entity.Grade;
import com.university.grade.entity.Student;
import com.university.grade.entity.Teacher;
import com.university.grade.entity.TeachingClass;
import com.university.grade.mapper.EnrollmentMapper;
import com.university.grade.mapper.GradeMapper;
import com.university.grade.mapper.StudentMapper;
import com.university.grade.mapper.TeacherMapper;
import com.university.grade.mapper.TeachingClassMapper;
import com.university.grade.service.TeacherGradeService;
import com.university.grade.utils.GradeUtils;
import com.university.grade.vo.StudentOptionVO;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeacherTeachingClassVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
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
 *   <li>成绩录入：正常/重修总评 = 平时×40% + 期末×60%；备注为“补考”时只需填写期末（补考）成绩，总评 = 补考成绩；</li>
 *   <li>支持修改成绩备注（补考、重修、缓考、缺考、作弊等）以及选课的“是否重修”标记；</li>
 *   <li>已审核通过（2）的成绩不允许修改；待审核（1）或已驳回（3）的成绩修改后回到草稿状态；</li>
 *   <li>提交审核：要求全部选课学生均已录入完整成绩（补考记录允许无平时成绩），草稿 / 被驳回的记录全部置为待审核（1）；</li>
 *   <li>支持为教学班添加学生（正常 / 重修 / 补考）及移除学生（已审核通过的不可移除）。</li>
 * </ul>
 */
@Service
@RequiredArgsConstructor
public class TeacherGradeServiceImpl implements TeacherGradeService {

    private final TeacherMapper teacherMapper;
    private final TeachingClassMapper teachingClassMapper;
    private final EnrollmentMapper enrollmentMapper;
    private final GradeMapper gradeMapper;
    private final StudentMapper studentMapper;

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
                .collect(Collectors.toMap(Enrollment::getStudentId, Function.identity(), (a, b) -> a));

        List<Grade> existingGrades = gradeMapper.selectList(Wrappers.<Grade>lambdaQuery()
                .eq(Grade::getTeachingClassId, teachingClass.getId()));
        Map<Long, Grade> gradeMap = existingGrades.stream()
                .collect(Collectors.toMap(Grade::getStudentId, Function.identity(), (a, b) -> a));

        // 先整体校验，再写入，避免部分成功
        Set<Long> studentIds = new HashSet<>();
        for (GradeSaveRequest.GradeItem item : request.grades()) {
            if (!studentIds.add(item.studentId())) {
                throw new BusinessException("成绩列表中包含重复的学生ID: " + item.studentId());
            }
            if (!enrollmentMap.containsKey(item.studentId())) {
                throw new BusinessException("学生（ID=" + item.studentId() + "）不在该教学班中");
            }
            Grade existing = gradeMap.get(item.studentId());
            if (existing != null && Integer.valueOf(2).equals(existing.getAuditStatus())) {
                throw new BusinessException("存在已审核通过的成绩，不能修改（学生ID=" + item.studentId() + "）");
            }
            if (item.isRetake() != null && item.isRetake() != 0 && item.isRetake() != 1) {
                throw new BusinessException("修读类型不合法（0-正常，1-重修）");
            }
            String remark = normalizeRemark(item.remark());
            boolean makeup = "补考".equals(remark);
            if (makeup) {
                if (item.finalScore() == null) {
                    throw new BusinessException("补考记录必须填写补考（期末）成绩");
                }
            } else if (item.usualScore() == null || item.finalScore() == null) {
                throw new BusinessException("请完整填写平时成绩与期末成绩（备注为“补考”的记录只需填写补考成绩）");
            }
        }

        LocalDateTime now = LocalDateTime.now();
        for (GradeSaveRequest.GradeItem item : request.grades()) {
            Enrollment enrollment = enrollmentMap.get(item.studentId());
            Integer isRetake = item.isRetake() != null ? item.isRetake() : enrollment.getIsRetake();
            // 允许修改“是否重修”标记（同步更新选课表）
            if (item.isRetake() != null && !item.isRetake().equals(enrollment.getIsRetake())) {
                enrollmentMapper.update(null, Wrappers.<Enrollment>lambdaUpdate()
                        .eq(Enrollment::getId, enrollment.getId())
                        .set(Enrollment::getIsRetake, item.isRetake()));
                enrollment.setIsRetake(item.isRetake());
            }
            String remark = normalizeRemark(item.remark());
            if (remark == null && Integer.valueOf(1).equals(isRetake)) {
                remark = "重修";
            }
            boolean makeup = "补考".equals(remark);
            BigDecimal usual = item.usualScore();
            BigDecimal finalScore = item.finalScore();
            BigDecimal total;
            if (makeup) {
                // 补考：总评即补考成绩（保留两位小数）
                total = finalScore.setScale(2, RoundingMode.HALF_UP);
            } else {
                total = GradeUtils.calcTotal(usual, finalScore);
            }

            Grade existing = gradeMap.get(item.studentId());
            if (existing == null) {
                Grade grade = new Grade();
                grade.setTeachingClassId(teachingClass.getId());
                grade.setStudentId(item.studentId());
                grade.setUsualScore(usual);
                grade.setFinalScore(finalScore);
                grade.setTotalScore(total);
                grade.setEntryTeacherId(userId);
                grade.setEnteredAt(now);
                grade.setAuditStatus(0);
                grade.setRemark(remark);
                gradeMapper.insert(grade);
            } else {
                // 修改后回到草稿状态，并清空之前的审核信息（待重新提交审核）
                gradeMapper.update(null, Wrappers.<Grade>lambdaUpdate()
                        .eq(Grade::getId, existing.getId())
                        .set(Grade::getUsualScore, usual)
                        .set(Grade::getFinalScore, finalScore)
                        .set(Grade::getTotalScore, total)
                        .set(Grade::getRemark, remark)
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
            boolean makeup = grade != null && "补考".equals(grade.getRemark());
            // 正常/重修要求平时、期末、总评齐全；补考允许无平时成绩，要求补考（期末）成绩与总评齐全
            boolean complete = grade != null
                    && grade.getFinalScore() != null
                    && grade.getTotalScore() != null
                    && (makeup || grade.getUsualScore() != null);
            if (!complete) {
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

    @Override
    public List<StudentOptionVO> listAvailableStudents(Long userId, Long teachingClassId, String keyword) {
        TeachingClass teachingClass = requireOwnedClass(userId, teachingClassId);
        String kw = keyword == null ? null : keyword.trim();
        if (kw != null && kw.isEmpty()) {
            kw = null;
        }
        return gradeMapper.selectAvailableStudents(teachingClass.getId(), kw);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void addStudent(Long userId, Long teachingClassId, AddStudentRequest request) {
        TeachingClass teachingClass = requireOwnedClass(userId, teachingClassId);
        Student student = studentMapper.selectById(request.studentId());
        if (student == null) {
            throw new BusinessException(404, "学生不存在");
        }
        if (!Integer.valueOf(1).equals(student.getStatus())) {
            throw new BusinessException(400, "该学生学籍状态不是在读，无法添加到教学班");
        }
        Integer isRetake = request.isRetake() == null ? 0 : request.isRetake();
        String remark = normalizeRemark(request.remark());
        if (remark == null && Integer.valueOf(1).equals(isRetake)) {
            remark = "重修";
        }

        Enrollment existing = enrollmentMapper.selectOne(Wrappers.<Enrollment>lambdaQuery()
                .eq(Enrollment::getTeachingClassId, teachingClass.getId())
                .eq(Enrollment::getStudentId, student.getId()));
        if (existing != null) {
            if (Integer.valueOf(1).equals(existing.getStatus())) {
                throw new BusinessException("该学生已在本教学班中");
            }
            // 曾退选的学生重新加入：恢复选课状态并更新重修标记
            enrollmentMapper.update(null, Wrappers.<Enrollment>lambdaUpdate()
                    .eq(Enrollment::getId, existing.getId())
                    .set(Enrollment::getStatus, 1)
                    .set(Enrollment::getIsRetake, isRetake));
        } else {
            Enrollment enrollment = new Enrollment();
            enrollment.setTeachingClassId(teachingClass.getId());
            enrollment.setStudentId(student.getId());
            enrollment.setIsRetake(isRetake);
            enrollment.setStatus(1);
            enrollment.setEnrollTime(LocalDateTime.now());
            enrollmentMapper.insert(enrollment);
        }

        // 补考、重修（或自定义备注）记录直接建立成绩草稿，便于教师随后录入成绩
        if (remark != null) {
            Grade grade = gradeMapper.selectOne(Wrappers.<Grade>lambdaQuery()
                    .eq(Grade::getTeachingClassId, teachingClass.getId())
                    .eq(Grade::getStudentId, student.getId()));
            if (grade == null) {
                Grade draft = new Grade();
                draft.setTeachingClassId(teachingClass.getId());
                draft.setStudentId(student.getId());
                draft.setEntryTeacherId(userId);
                draft.setEnteredAt(LocalDateTime.now());
                draft.setAuditStatus(0);
                draft.setRemark(remark);
                gradeMapper.insert(draft);
            } else if (!Integer.valueOf(2).equals(grade.getAuditStatus())) {
                gradeMapper.update(null, Wrappers.<Grade>lambdaUpdate()
                        .eq(Grade::getId, grade.getId())
                        .set(Grade::getRemark, remark));
            }
        }
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void removeStudent(Long userId, Long teachingClassId, Long studentId) {
        TeachingClass teachingClass = requireOwnedClass(userId, teachingClassId);
        Enrollment enrollment = enrollmentMapper.selectOne(Wrappers.<Enrollment>lambdaQuery()
                .eq(Enrollment::getTeachingClassId, teachingClass.getId())
                .eq(Enrollment::getStudentId, studentId));
        if (enrollment == null) {
            throw new BusinessException(404, "该学生不在本教学班中");
        }
        Grade grade = gradeMapper.selectOne(Wrappers.<Grade>lambdaQuery()
                .eq(Grade::getTeachingClassId, teachingClass.getId())
                .eq(Grade::getStudentId, studentId));
        if (grade != null && Integer.valueOf(2).equals(grade.getAuditStatus())) {
            throw new BusinessException("该学生成绩已审核通过，不能移除");
        }
        if (grade != null) {
            gradeMapper.deleteById(grade.getId());
        }
        enrollmentMapper.deleteById(enrollment.getId());
    }

    private String normalizeRemark(String remark) {
        if (remark == null) {
            return null;
        }
        String trimmed = remark.trim();
        return trimmed.isEmpty() ? null : trimmed;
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
