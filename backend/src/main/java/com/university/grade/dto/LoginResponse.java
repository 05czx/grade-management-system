package com.university.grade.dto;

/**
 * 登录成功响应。
 *
 * @param token      JWT 令牌
 * @param tokenType  令牌类型（Bearer）
 * @param expiresIn  过期时间（毫秒）
 * @param userInfo   当前用户信息
 */
public record LoginResponse(String token, String tokenType, long expiresIn, UserInfoDTO userInfo) {
}
