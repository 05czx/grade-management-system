package com.university.grade.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 用户表：管理员 / 教师 / 学生统一账号。
 */
@Data
@TableName("sys_user")
public class SysUser {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 登录账号（管理员账号 / 教师工号 / 学生学号） */
    private String username;

    /** 登录密码（BCrypt 密文） */
    private String password;

    /** 真实姓名 */
    private String realName;

    /** 角色：ADMIN / TEACHER / STUDENT */
    private String role;

    /** 性别：0-未知，1-男，2-女 */
    private Integer gender;

    private String phone;

    private String email;

    private String avatar;

    /** 账号状态：1-启用，0-禁用 */
    private Integer status;

    private LocalDateTime lastLoginTime;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}
