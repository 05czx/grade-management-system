package com.university.grade.controller;

import com.university.grade.common.PageResult;
import com.university.grade.common.Result;
import com.university.grade.dto.GradeAuditRequest;
import com.university.grade.dto.GradeQuery;
import com.university.grade.security.LoginUser;
import com.university.grade.service.AdminGradeService;
import com.university.grade.vo.GradePageVO;
import com.university.grade.vo.GradeStatisticsVO;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Map;

/**
 * 管理员端成绩管理接口（仅 ADMIN 角色可访问）。
 */
@RestController
@RequestMapping("/api/admin")
@PreAuthorize("hasRole('ADMIN')")
@RequiredArgsConstructor
public class AdminGradeController {

    private static final DateTimeFormatter FILE_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final AdminGradeService adminGradeService;

    /**
     * 多条件分页查询成绩：专业 / 班级 / 课程 / 学期 / 教学班 / 审核状态 / 关键字。
     */
    @GetMapping("/grades/page")
    public Result<PageResult<GradePageVO>> page(@ModelAttribute GradeQuery query) {
        return Result.success(adminGradeService.pageGrades(query));
    }

    /**
     * 批量审核成绩（通过 / 驳回）。
     */
    @PostMapping("/grades/audit")
    public Result<Void> audit(@AuthenticationPrincipal LoginUser loginUser,
                              @Valid @RequestBody GradeAuditRequest request) {
        adminGradeService.auditGrades(loginUser.getId(), request);
        return Result.success("审核完成", null);
    }

    /**
     * 成绩统计（仅统计已审核通过的：总览指标、分数段分布、按教学班汇总）。
     */
    @GetMapping("/grades/statistics")
    public Result<GradeStatisticsVO> statistics(@ModelAttribute GradeQuery query) {
        return Result.success(adminGradeService.statistics(query));
    }

    /**
     * 导出成绩明细 CSV（当前筛选条件，UTF-8 带 BOM，可用 Excel 打开）。
     */
    @GetMapping("/grades/export")
    public ResponseEntity<byte[]> exportGrades(@ModelAttribute GradeQuery query) {
        byte[] data = adminGradeService.exportGradesCsv(query);
        return csvResponse(data, "grades_" + LocalDateTime.now().format(FILE_TIME));
    }

    /**
     * 导出成绩统计 CSV（按教学班汇总）。
     */
    @GetMapping("/grades/statistics/export")
    public ResponseEntity<byte[]> exportStatistics(@ModelAttribute GradeQuery query) {
        byte[] data = adminGradeService.exportStatisticsCsv(query);
        return csvResponse(data, "grade_statistics_" + LocalDateTime.now().format(FILE_TIME));
    }

    /**
     * 成绩查询页面筛选项：专业、班级、课程、学期。
     */
    @GetMapping("/grades/filter-options")
    public Result<Map<String, Object>> filterOptions() {
        return Result.success(adminGradeService.getFilterOptions());
    }

    private static ResponseEntity<byte[]> csvResponse(byte[] data, String filename) {
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION,
                        ContentDisposition.attachment().filename(filename + ".csv").build().toString())
                .contentType(MediaType.parseMediaType("text/csv;charset=UTF-8"))
                .body(data);
    }
}
