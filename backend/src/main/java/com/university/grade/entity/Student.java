package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 学生信息表。
 */
@Data
@TableName("student")
public class Student {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 关联用户 ID（sys_user.id） */
    private Long userId;

    /** 学号 */
    private String studentNo;

    /** 所属行政班级 ID（class_info.id） */
    private Long classId;

    /** 入学年份 */
    private Integer enrollYear;

    /** 学籍状态：1-在读，2-休学，3-退学，4-毕业 */
    private Integer status;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
