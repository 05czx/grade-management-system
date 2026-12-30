package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 课程表。
 */
@Data
@TableName("course")
public class Course {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 课程编号 */
    private String courseCode;

    /** 课程名称 */
    private String courseName;

    /** 开课学院 ID（college.id） */
    private Long collegeId;

    /** 课程性质：1-必修，2-选修 */
    private Integer courseType;

    /** 学分 */
    private BigDecimal credit;

    /** 总学时 */
    private Integer totalHours;

    /** 考核方式：1-考试，2-考查 */
    private Integer assessmentType;

    private String description;

    /** 状态：1-启用，0-停用 */
    private Integer status;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
