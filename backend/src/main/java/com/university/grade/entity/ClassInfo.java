package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 行政班级表。
 */
@Data
@TableName("class_info")
public class ClassInfo {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 班级编号 */
    private String classCode;

    /** 班级名称 */
    private String className;

    /** 所属专业 ID（major.id） */
    private Long majorId;

    /** 年级（入学年份） */
    private Integer gradeYear;

    /** 班级序号 */
    private Integer classNo;

    /** 班主任/辅导员 ID（teacher.id） */
    private Long headTeacherId;

    /** 状态：1-在读，0-已毕业/停用 */
    private Integer status;

    private String remark;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
