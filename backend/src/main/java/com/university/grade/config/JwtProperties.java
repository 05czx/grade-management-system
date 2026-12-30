package com.university.grade.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * JWT 配置（对应 application.yml 中 app.jwt.*）。
 *
 * @param secret     签名密钥（HS256，长度不少于 32 字节）
 * @param expiration 过期时间（毫秒）
 * @param header     请求头名称
 * @param prefix     令牌前缀
 */
@ConfigurationProperties(prefix = "app.jwt")
public record JwtProperties(String secret, long expiration, String header, String prefix) {

    public JwtProperties {
        if (header == null || header.isBlank()) {
            header = "Authorization";
        }
        if (prefix == null) {
            prefix = "Bearer ";
        }
        if (expiration <= 0) {
            expiration = 86_400_000L;
        }
    }
}
