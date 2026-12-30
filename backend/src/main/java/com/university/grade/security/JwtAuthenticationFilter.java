package com.university.grade.security;

import com.university.grade.config.JwtProperties;
import com.university.grade.utils.JwtUtils;
import io.jsonwebtoken.Claims;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/**
 * JWT 认证过滤器：解析请求头中的 Bearer Token，校验通过后从数据库加载用户并写入 SecurityContext。
 * <p>每次请求都会通过 UserDetailsService 读取最新用户信息，因此账号被禁用或角色变更后会立即生效。</p>
 * <p>该过滤器由 SecurityConfig 手动创建并加入过滤器链，不作为独立的 Servlet Filter Bean 注册。</p>
 */
@Slf4j
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private final JwtUtils jwtUtils;
    private final JwtProperties jwtProperties;
    private final UserDetailsService userDetailsService;

    public JwtAuthenticationFilter(JwtUtils jwtUtils,
                                   JwtProperties jwtProperties,
                                   UserDetailsService userDetailsService) {
        this.jwtUtils = jwtUtils;
        this.jwtProperties = jwtProperties;
        this.userDetailsService = userDetailsService;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain filterChain) throws ServletException, IOException {
        String header = request.getHeader(jwtProperties.header());
        if (!StringUtils.hasText(header) || !header.startsWith(jwtProperties.prefix())) {
            filterChain.doFilter(request, response);
            return;
        }

        String token = header.substring(jwtProperties.prefix().length()).trim();
        try {
            Claims claims = jwtUtils.parseToken(token);
            Long userId = Long.valueOf(claims.getSubject());
            String username = claims.get(JwtUtils.CLAIM_USERNAME, String.class);

            if (username != null && SecurityContextHolder.getContext().getAuthentication() == null) {
                LoginUser loginUser = (LoginUser) userDetailsService.loadUserByUsername(username);
                // 令牌中的用户 ID 必须与用户名对应的用户一致，且账号处于启用状态
                if (loginUser.getId().equals(userId) && loginUser.isEnabled()) {
                    UsernamePasswordAuthenticationToken authentication = new UsernamePasswordAuthenticationToken(
                            loginUser, null, loginUser.getAuthorities());
                    authentication.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));
                    SecurityContextHolder.getContext().setAuthentication(authentication);
                }
            }
        } catch (Exception e) {
            log.debug("JWT 校验失败: {}", e.getMessage());
            SecurityContextHolder.clearContext();
        }

        filterChain.doFilter(request, response);
    }
}
