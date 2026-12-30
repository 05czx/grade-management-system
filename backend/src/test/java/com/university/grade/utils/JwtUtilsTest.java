package com.university.grade.utils;

import com.university.grade.config.JwtProperties;
import io.jsonwebtoken.Claims;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

/**
 * JWT 工具类单元测试（不依赖 Spring 容器和数据库）。
 */
class JwtUtilsTest {

    @Test
    void generateAndParseToken() {
        JwtProperties properties = new JwtProperties(
                "unit-test-jwt-secret-key-0123456789-abcdefghijklmnopqrstuvwxyz",
                3_600_000L, "Authorization", "Bearer ");
        JwtUtils jwtUtils = new JwtUtils(properties);

        String token = jwtUtils.generateToken(7L, "2023010101", "王浩然", "STUDENT");
        assertNotNull(token);

        Claims claims = jwtUtils.parseToken(token);
        assertEquals("7", claims.getSubject());
        assertEquals("2023010101", claims.get(JwtUtils.CLAIM_USERNAME, String.class));
        assertEquals("王浩然", claims.get(JwtUtils.CLAIM_REAL_NAME, String.class));
        assertEquals("STUDENT", claims.get(JwtUtils.CLAIM_ROLE, String.class));
    }
}
