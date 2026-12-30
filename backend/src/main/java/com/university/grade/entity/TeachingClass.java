package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 教学班表（课程 + 教师 + 学期 的开课记录）。
 */
@Data
@TableName("teaching_class")
public class TeachingClass {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 教学班编号 */
    private String teachingClassCode;

    /** 教学班名称 */
    private String teachingClassName;

    /** 课程 ID（course.id） */
    private Long courseId;

    /** 授课教师 ID（teacher.id） */
    private Long teacherId;

    /** 开课学期 ID（semester.id） */
    private Long semesterId;

    /** 学年（冗余字段，与学期表保持一致） */
    private String academicYear;

    /** 学期：1-第一学期，2-第二学期（冗余字段） */
    private Integer term;

    /** 教学班容量 */
    private Integer capacity;

    /** 上课时间与地点 */
    private String classTime;

    /** 状态：1-正常，0-停用 */
    private Integer status;

    private String remark;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
