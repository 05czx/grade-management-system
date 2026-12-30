package com.university.grade.vo;

import java.math.BigDecimal;
import java.util.List;

/**
 * 学生 GPA 计算结果（4.0 制，按学分加权）。
 *
 * @param gpa             总平均绩点
 * @param weightedAverage 学分加权平均分
 * @param totalCredits    总学分
 * @param courseCount     计入统计的课程门次
 * @param semesterCount   学期数
 * @param semesters       各学期 GPA
 */
public record GpaVO(BigDecimal gpa, BigDecimal weightedAverage, BigDecimal totalCredits,
                    int courseCount, int semesterCount, List<SemesterGpa> semesters) {

    /**
     * 单个学期的 GPA。
     */
    public record SemesterGpa(Long semesterId, String semesterCode, String semesterName,
                              BigDecimal gpa, BigDecimal weightedAverage,
                              BigDecimal totalCredits, int courseCount) {
    }
}
