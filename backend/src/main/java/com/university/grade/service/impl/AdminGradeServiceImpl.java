package com.university.grade.service.impl;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.university.grade.common.PageResult;
import com.university.grade.common.exception.BusinessException;
import com.university.grade.dto.GradeAuditRequest;
import com.university.grade.dto.GradeQuery;
import com.university.grade.entity.ClassInfo;
import com.university.grade.entity.Course;
import com.university.grade.entity.Grade;
import com.university.grade.entity.Major;
import com.university.grade.entity.Semester;
import com.university.grade.mapper.ClassInfoMapper;
import com.university.grade.mapper.CourseMapper;
import com.university.grade.mapper.GradeMapper;
import com.university.grade.mapper.MajorMapper;
import com.university.grade.mapper.SemesterMapper;
import com.university.grade.service.AdminGradeService;
import com.university.grade.utils.GradeUtils;
import com.university.grade.vo.GradePageVO;
import com.university.grade.vo.GradeStatisticsVO;
import com.university.grade.vo.TeachingClassStatisticsVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * 管理员端成绩管理实现。
 */
@Service
@RequiredArgsConstructor
public class AdminGradeServiceImpl implements AdminGradeService {

    private static final DateTimeFormatter DATE_TIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
    private static final BigDecimal ZERO = BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);

    private final GradeMapper gradeMapper;
    private final MajorMapper majorMapper;
    private final ClassInfoMapper classInfoMapper;
    private final CourseMapper courseMapper;
    private final SemesterMapper semesterMapper;

    @Override
    public PageResult<GradePageVO> pageGrades(GradeQuery query) {
        GradeQuery q = normalize(query);
        Page<GradePageVO> page = new Page<>(q.getPageNum(), q.getPageSize());
        IPage<GradePageVO> result = gradeMapper.selectAdminGradePage(page, q);
        return PageResult.of(result);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void auditGrades(Long adminUserId, GradeAuditRequest request) {
        String action = request.action() == null ? "" : request.action().trim().toUpperCase(Locale.ROOT);
        boolean approve = "APPROVE".equals(action);
        boolean reject = "REJECT".equals(action);
        if (!approve && !reject) {
            throw new BusinessException("审核动作只能为 APPROVE（通过）或 REJECT（驳回）");
        }
        String remark = request.remark() == null ? "" : request.remark().trim();
        if (reject && remark.isEmpty()) {
            throw new BusinessException("驳回成绩时必须填写审核意见");
        }

        List<Long> ids = request.gradeIds().stream().distinct().toList();
        if (ids.isEmpty()) {
            throw new BusinessException("请选择要审核的成绩");
        }
        List<Grade> grades = gradeMapper.selectByIds(ids);
        if (grades.size() != ids.size()) {
            throw new BusinessException("部分成绩记录不存在，请刷新后重试");
        }
        for (Grade grade : grades) {
            if (!Integer.valueOf(1).equals(grade.getAuditStatus())) {
                throw new BusinessException("只能审核“待审核”状态的成绩（成绩ID=" + grade.getId() + "）");
            }
        }

        int newStatus = approve ? 2 : 3;
        LocalDateTime now = LocalDateTime.now();
        gradeMapper.update(null, Wrappers.<Grade>lambdaUpdate()
                .in(Grade::getId, ids)
                .eq(Grade::getAuditStatus, 1)
                .set(Grade::getAuditStatus, newStatus)
                .set(Grade::getAuditorId, adminUserId)
                .set(Grade::getAuditedAt, now)
                .set(Grade::getAuditRemark, remark.isEmpty() ? null : remark));
    }

    @Override
    public GradeStatisticsVO statistics(GradeQuery query) {
        GradeQuery q = normalize(query);
        GradeStatisticsVO stats = gradeMapper.selectGradeStatistics(q);
        if (stats == null) {
            stats = new GradeStatisticsVO();
        }
        long excellent = nvl(stats.getExcellentCount());
        long good = nvl(stats.getGoodCount());
        long medium = nvl(stats.getMediumCount());
        long pass = nvl(stats.getPassCount());
        long fail = nvl(stats.getFailCount());

        stats.setTotalCount(nvl(stats.getTotalCount()));
        stats.setExcellentCount(excellent);
        stats.setGoodCount(good);
        stats.setMediumCount(medium);
        stats.setPassCount(pass);
        stats.setFailCount(fail);
        if (stats.getAverageScore() == null) {
            stats.setAverageScore(ZERO);
        }
        if (stats.getMaxScore() == null) {
            stats.setMaxScore(ZERO);
        }
        if (stats.getMinScore() == null) {
            stats.setMinScore(ZERO);
        }
        if (stats.getPassingRate() == null) {
            stats.setPassingRate(ZERO);
        }
        if (stats.getExcellentRate() == null) {
            stats.setExcellentRate(ZERO);
        }
        stats.setDistribution(GradeUtils.buildDistribution(excellent, good, medium, pass, fail));
        stats.setByTeachingClass(gradeMapper.selectTeachingClassStatistics(q));
        return stats;
    }

    @Override
    public byte[] exportGradesCsv(GradeQuery query) {
        GradeQuery q = normalize(query);
        List<GradePageVO> rows = gradeMapper.selectAdminGradeList(q);
        StringBuilder sb = new StringBuilder("\uFEFF");
        appendRow(sb, List.of("学号", "姓名", "专业", "班级", "课程编号", "课程名称", "教学班", "授课教师",
                "学期", "学年", "学期序号", "平时成绩", "期末成绩", "总评成绩", "学分", "重修", "审核状态",
                "录入教师", "录入时间", "审核人", "审核时间", "审核意见", "备注"));
        for (GradePageVO r : rows) {
            appendRow(sb, List.of(
                    str(r.getStudentNo()), str(r.getStudentName()), str(r.getMajorName()), str(r.getClassName()),
                    str(r.getCourseCode()), str(r.getCourseName()), str(r.getTeachingClassName()), str(r.getTeacherName()),
                    str(r.getSemesterName()), str(r.getAcademicYear()), termText(r.getTerm()),
                    num(r.getUsualScore()), num(r.getFinalScore()), num(r.getTotalScore()), num(r.getCredit()),
                    Integer.valueOf(1).equals(r.getIsRetake()) ? "是" : "否",
                    auditStatusText(r.getAuditStatus()), str(r.getEntryTeacherName()), dt(r.getEnteredAt()),
                    str(r.getAuditorName()), dt(r.getAuditedAt()), str(r.getAuditRemark()), str(r.getRemark())));
        }
        return sb.toString().getBytes(StandardCharsets.UTF_8);
    }

    @Override
    public byte[] exportStatisticsCsv(GradeQuery query) {
        GradeQuery q = normalize(query);
        List<TeachingClassStatisticsVO> rows = gradeMapper.selectTeachingClassStatistics(q);
        StringBuilder sb = new StringBuilder("\uFEFF");
        appendRow(sb, List.of("教学班编号", "教学班名称", "课程名称", "学分", "授课教师", "学期", "学年", "学期序号",
                "人数", "平均分", "最高分", "最低分", "优秀人数", "良好人数", "中等人数", "及格人数", "不及格人数",
                "及格率(%)", "优秀率(%)"));
        for (TeachingClassStatisticsVO s : rows) {
            appendRow(sb, List.of(
                    str(s.getTeachingClassCode()), str(s.getTeachingClassName()), str(s.getCourseName()),
                    num(s.getCredit()), str(s.getTeacherName()), str(s.getSemesterName()), str(s.getAcademicYear()),
                    termText(s.getTerm()), String.valueOf(nvl(s.getTotalCount())), num(s.getAverageScore()),
                    num(s.getMaxScore()), num(s.getMinScore()),
                    String.valueOf(nvl(s.getExcellentCount())), String.valueOf(nvl(s.getGoodCount())),
                    String.valueOf(nvl(s.getMediumCount())), String.valueOf(nvl(s.getPassCount())),
                    String.valueOf(nvl(s.getFailCount())), num(s.getPassingRate()), num(s.getExcellentRate())));
        }
        return sb.toString().getBytes(StandardCharsets.UTF_8);
    }

    @Override
    public Map<String, Object> getFilterOptions() {
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("majors", majorMapper.selectList(Wrappers.<Major>lambdaQuery().orderByAsc(Major::getId))
                .stream()
                .map(m -> Map.<String, Object>of("id", m.getId(), "code", m.getMajorCode(), "name", m.getMajorName()))
                .toList());
        result.put("classes", classInfoMapper.selectList(Wrappers.<ClassInfo>lambdaQuery().orderByAsc(ClassInfo::getId))
                .stream()
                .map(c -> Map.<String, Object>of("id", c.getId(), "code", c.getClassCode(),
                        "name", c.getClassName(), "majorId", c.getMajorId()))
                .toList());
        result.put("courses", courseMapper.selectList(Wrappers.<Course>lambdaQuery().orderByAsc(Course::getId))
                .stream()
                .map(c -> Map.<String, Object>of("id", c.getId(), "code", c.getCourseCode(),
                        "name", c.getCourseName(), "credit", c.getCredit()))
                .toList());
        result.put("semesters", semesterMapper.selectList(Wrappers.<Semester>lambdaQuery().orderByDesc(Semester::getId))
                .stream()
                .map(s -> Map.<String, Object>of("id", s.getId(), "code", s.getSemesterCode(),
                        "name", s.getSemesterName(), "isCurrent", s.getIsCurrent(),
                        "academicYear", s.getAcademicYear(), "term", s.getTerm()))
                .toList());
        return result;
    }

    private static GradeQuery normalize(GradeQuery query) {
        GradeQuery q = query == null ? new GradeQuery() : query;
        if (q.getPageNum() == null || q.getPageNum() < 1) {
            q.setPageNum(1);
        }
        if (q.getPageSize() == null || q.getPageSize() < 1) {
            q.setPageSize(10);
        }
        if (q.getPageSize() > 100) {
            q.setPageSize(100);
        }
        if (q.getKeyword() != null) {
            String keyword = q.getKeyword().trim();
            q.setKeyword(keyword.isEmpty() ? null : keyword);
        }
        return q;
    }

    private static void appendRow(StringBuilder sb, List<String> cells) {
        for (int i = 0; i < cells.size(); i++) {
            if (i > 0) {
                sb.append(',');
            }
            sb.append(csv(cells.get(i)));
        }
        sb.append("\r\n");
    }

    private static String csv(String value) {
        if (value == null) {
            return "";
        }
        if (value.contains(",") || value.contains("\"") || value.contains("\n") || value.contains("\r")) {
            return "\"" + value.replace("\"", "\"\"") + "\"";
        }
        return value;
    }

    private static String str(String value) {
        return value == null ? "" : value;
    }

    private static String num(BigDecimal value) {
        return value == null ? "" : value.toPlainString();
    }

    private static String dt(LocalDateTime value) {
        return value == null ? "" : DATE_TIME.format(value);
    }

    private static String termText(Integer term) {
        if (term == null) {
            return "";
        }
        return switch (term) {
            case 1 -> "第一学期";
            case 2 -> "第二学期";
            default -> String.valueOf(term);
        };
    }

    private static String auditStatusText(Integer status) {
        if (status == null) {
            return "";
        }
        return switch (status) {
            case 0 -> "未提交";
            case 1 -> "待审核";
            case 2 -> "已通过";
            case 3 -> "已驳回";
            default -> String.valueOf(status);
        };
    }

    private static long nvl(Long value) {
        return value == null ? 0L : value;
    }
}
