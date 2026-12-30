package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 教师信息表。
 */
@Data
@TableName("teacher")
public class Teacher {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 关联用户 ID（sys_user.id） */
    private Long userId;

    /** 教师工号 */
    private String teacherNo;

    /** 所属学院 ID（college.id） */
    private Long collegeId;

    /** 职称 */
    private String title;

    /** 入职日期 */
    private LocalDate hireDate;

    /** 状态：1-在职，0-离职 */
    private Integer status;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
