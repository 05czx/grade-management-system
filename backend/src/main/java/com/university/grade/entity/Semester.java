package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 学期表（学年 / 学期 / 起止日期 / 当前学期标识）。
 */
@Data
@TableName("semester")
public class Semester {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 学期编码（如 2025-2026-1） */
    private String semesterCode;

    /** 学年（如 2025-2026） */
    private String academicYear;

    /** 学期：1-第一学期，2-第二学期 */
    private Integer term;

    /** 学期名称 */
    private String semesterName;

    private LocalDate startDate;

    private LocalDate endDate;

    /** 是否当前学期：1-是，0-否 */
    private Integer isCurrent;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
