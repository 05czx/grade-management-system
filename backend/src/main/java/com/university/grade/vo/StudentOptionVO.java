package com.university.grade.vo;

import lombok.Data;

/**
 * 可添加到教学班的学生选项（教师端“添加学生”对话框使用）。
 */
@Data
public class StudentOptionVO {

    private Long studentId;
    private String studentNo;
    private String studentName;
    private String className;
}
