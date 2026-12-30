package com.university.grade.dto;

import com.university.grade.entity.SysUser;

/**
 * 用户基础信息（不含密码等敏感字段）。
 */
public record UserInfoDTO(Long id, String username, String realName, String role,
                          String phone, String email) {

    public static UserInfoDTO from(SysUser user) {
        return new UserInfoDTO(
                user.getId(),
                user.getUsername(),
                user.getRealName(),
                user.getRole(),
                user.getPhone(),
                user.getEmail());
    }
}
