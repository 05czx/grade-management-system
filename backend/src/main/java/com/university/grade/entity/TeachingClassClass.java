package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 教学班授课对象表：教学班面向的行政班级。
 * <p>该表使用联合主键 (teaching_class_id, class_id)，MyBatis-Plus 的 BaseMapper 不支持按联合主键的
 * updateById/deleteById，请使用 Wrapper（LambdaQueryWrapper）进行条件操作。</p>
 */
@Data
@TableName("teaching_class_class")
public class TeachingClassClass {

    /** 教学班 ID（teaching_class.id） */
    private Long teachingClassId;

    /** 行政班级 ID（class_info.id） */
    private Long classId;

    private LocalDateTime createdAt;
}
