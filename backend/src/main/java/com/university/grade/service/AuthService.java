package com.university.grade.service;

import com.university.grade.dto.LoginRequest;
import com.university.grade.dto.LoginResponse;
import com.university.grade.dto.UserInfoDTO;

/**
 * 认证服务。
 */
public interface AuthService {

    /**
     * 账号密码登录，校验成功后签发 JWT。
     */
    LoginResponse login(LoginRequest request);

    /**
     * 获取当前登录用户信息。
     */
    UserInfoDTO currentUser(Long userId);
}
