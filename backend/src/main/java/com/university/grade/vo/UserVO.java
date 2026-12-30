package com.university.grade.vo;

import lombok.Data;

import java.time.LocalDateTime;

/**
 * 用户列表 / 用户信息返回对象（不包含密码）。
 */
@Data
public class UserVO {

    private Long id;
    private String username;
    private String realName;
    /** 角色：ADMIN / TEACHER / STUDENT */
    private String role;
    /** 性别：0-未知，1-男，2-女 */
    private Integer gender;
    private String phone;
    private String email;
    /** 账号状态：1-启用，0-禁用 */
    private Integer status;
    private LocalDateTime lastLoginTime;
    private LocalDateTime createdAt;
}
