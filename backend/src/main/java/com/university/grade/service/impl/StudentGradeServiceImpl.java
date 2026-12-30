package com.university.grade.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.university.grade.common.exception.BusinessException;
import com.university.grade.entity.Student;
import com.university.grade.mapper.GradeMapper;
import com.university.grade.mapper.StudentMapper;
import com.university.grade.service.StudentGradeService;
import com.university.grade.utils.GradeUtils;
import com.university.grade.vo.GpaVO;
import com.university.grade.vo.GradeDistributionVO;
import com.university.grade.vo.StudentTranscriptVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 学生端成绩服务实现。
 * <p>成绩单、GPA 与成绩分布均只统计审核通过（audit_status = 2）的成绩；
 * GPA 采用 4.0 制绩点换算并按学分加权，同一课程多次修读（重修）时按各次已通过成绩分别计入。</p>
 */
@Service
@RequiredArgsConstructor
public class StudentGradeServiceImpl implements StudentGradeService {

    private static final BigDecimal ZERO = BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);

    private final StudentMapper studentMapper;
    private final GradeMapper gradeMapper;

    @Override
    public List<StudentTranscriptVO> transcript(Long userId, Long semesterId) {
        Student student = requireStudent(userId);
        List<StudentTranscriptVO> rows = gradeMapper.selectStudentTranscript(student.getId(), semesterId);
        for (StudentTranscriptVO row : rows) {
            row.setGradePoint(GradeUtils.toGradePoint(row.getTotalScore()));
        }
        return rows;
    }

    @Override
    public GpaVO gpa(Long userId, Long semesterId) {
        Student student = requireStudent(userId);
        List<StudentTranscriptVO> rows = gradeMapper.selectStudentTranscript(student.getId(), semesterId);

        Stats overall = calculate(rows);
        Map<Long, List<StudentTranscriptVO>> grouped = new LinkedHashMap<>();
        for (StudentTranscriptVO row : rows) {
            grouped.computeIfAbsent(row.getSemesterId(), k -> new ArrayList<>()).add(row);
        }

        List<GpaVO.SemesterGpa> semesters = new ArrayList<>();
        for (Map.Entry<Long, List<StudentTranscriptVO>> entry : grouped.entrySet()) {
            List<StudentTranscriptVO> semesterRows = entry.getValue();
            StudentTranscriptVO first = semesterRows.get(0);
            Stats stats = calculate(semesterRows);
            semesters.add(new GpaVO.SemesterGpa(
                    first.getSemesterId(), first.getSemesterCode(), first.getSemesterName(),
                    stats.gpa(), stats.weightedAverage(), stats.totalCredits(), stats.courseCount()));
        }

        return new GpaVO(overall.gpa(), overall.weightedAverage(), overall.totalCredits(),
                overall.courseCount(), semesters.size(), semesters);
    }

    @Override
    public GradeDistributionVO distribution(Long userId, Long semesterId) {
        Student student = requireStudent(userId);
        List<StudentTranscriptVO> rows = gradeMapper.selectStudentTranscript(student.getId(), semesterId);

        int total = 0;
        long excellent = 0;
        long good = 0;
        long medium = 0;
        long pass = 0;
        long fail = 0;
        BigDecimal sum = BigDecimal.ZERO;
        BigDecimal max = null;
        BigDecimal min = null;

        for (StudentTranscriptVO row : rows) {
            BigDecimal score = row.getTotalScore();
            if (score == null) {
                continue;
            }
            total++;
            sum = sum.add(score);
            max = (max == null || score.compareTo(max) > 0) ? score : max;
            min = (min == null || score.compareTo(min) < 0) ? score : min;
            if (score.compareTo(new BigDecimal("90")) >= 0) {
                excellent++;
            } else if (score.compareTo(new BigDecimal("80")) >= 0) {
                good++;
            } else if (score.compareTo(new BigDecimal("70")) >= 0) {
                medium++;
            } else if (score.compareTo(new BigDecimal("60")) >= 0) {
                pass++;
            } else {
                fail++;
            }
        }

        BigDecimal average = total == 0 ? ZERO : sum.divide(BigDecimal.valueOf(total), 2, RoundingMode.HALF_UP);
        BigDecimal maxScore = max == null ? ZERO : max.setScale(2, RoundingMode.HALF_UP);
        BigDecimal minScore = min == null ? ZERO : min.setScale(2, RoundingMode.HALF_UP);
        return new GradeDistributionVO(total, average, maxScore, minScore,
                GradeUtils.buildDistribution(excellent, good, medium, pass, fail));
    }

    /**
     * 计算学分加权绩点与加权平均分。
     */
    private static Stats calculate(List<StudentTranscriptVO> rows) {
        BigDecimal creditSum = BigDecimal.ZERO;
        BigDecimal gpWeighted = BigDecimal.ZERO;
        BigDecimal scoreWeighted = BigDecimal.ZERO;
        int count = 0;

        for (StudentTranscriptVO row : rows) {
            if (row.getTotalScore() == null) {
                continue;
            }
            BigDecimal credit = row.getCredit() == null ? BigDecimal.ZERO : row.getCredit();
            BigDecimal gp = GradeUtils.toGradePoint(row.getTotalScore());
            gpWeighted = gpWeighted.add(gp.multiply(credit));
            scoreWeighted = scoreWeighted.add(row.getTotalScore().multiply(credit));
            creditSum = creditSum.add(credit);
            count++;
        }

        BigDecimal gpa = creditSum.signum() > 0
                ? gpWeighted.divide(creditSum, 2, RoundingMode.HALF_UP)
                : ZERO;
        BigDecimal weightedAverage = creditSum.signum() > 0
                ? scoreWeighted.divide(creditSum, 2, RoundingMode.HALF_UP)
                : ZERO;
        return new Stats(gpa, weightedAverage, creditSum.setScale(2, RoundingMode.HALF_UP), count);
    }

    private Student requireStudent(Long userId) {
        Student student = studentMapper.selectOne(Wrappers.<Student>lambdaQuery().eq(Student::getUserId, userId));
        if (student == null) {
            throw new BusinessException(403, "当前账号未关联学生信息");
        }
        return student;
    }

    private record Stats(BigDecimal gpa, BigDecimal weightedAverage, BigDecimal totalCredits, int courseCount) {
    }
}
