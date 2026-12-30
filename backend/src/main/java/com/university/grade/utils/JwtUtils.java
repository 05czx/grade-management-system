package com.university.grade.utils;

import com.university.grade.config.JwtProperties;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Component;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;

/**
 * JWT 工具类：基于 JJWT 0.12.x 生成与解析 HS256 令牌。
 */
@Component
public class JwtUtils {

    public static final String CLAIM_USERNAME = "username";
    public static final String CLAIM_REAL_NAME = "realName";
    public static final String CLAIM_ROLE = "role";

    private final JwtProperties properties;
    private final SecretKey key;

    public JwtUtils(JwtProperties properties) {
        this.properties = properties;
        byte[] secretBytes = properties.secret() == null
                ? new byte[0]
                : properties.secret().getBytes(StandardCharsets.UTF_8);
        if (secretBytes.length < 32) {
            throw new IllegalStateException("JWT 密钥长度必须不少于 32 字节，请检查 app.jwt.secret 配置");
        }
        this.key = Keys.hmacShaKeyFor(secretBytes);
    }

    /**
     * 生成令牌：subject 为用户 ID，并携带用户名、姓名、角色声明。
     */
    public String generateToken(Long userId, String username, String realName, String role) {
        Date now = new Date();
        Date expiry = new Date(now.getTime() + properties.expiration());
        return Jwts.builder()
                .subject(String.valueOf(userId))
                .claim(CLAIM_USERNAME, username)
                .claim(CLAIM_REAL_NAME, realName)
                .claim(CLAIM_ROLE, role)
                .issuedAt(now)
                .expiration(expiry)
                .signWith(key)
                .compact();
    }

    /**
     * 解析并校验令牌，失败时抛出 JWT 异常。
     */
    public Claims parseToken(String token) {
        return Jwts.parser()
                .verifyWith(key)
                .build()
                .parseSignedClaims(token)
                .getPayload();
    }

    public long getExpiration() {
        return properties.expiration();
    }
}
