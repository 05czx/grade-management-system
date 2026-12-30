package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 选课表：学生 - 教学班 选课记录。
 */
@Data
@TableName("enrollment")
public class Enrollment {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 教学班 ID（teaching_class.id） */
    private Long teachingClassId;

    /** 学生 ID（student.id） */
    private Long studentId;

    /** 选课时间 */
    private LocalDateTime enrollTime;

    /** 是否重修：1-是，0-否 */
    private Integer isRetake;

    /** 选课状态：1-已选，0-已退选 */
    private Integer status;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
