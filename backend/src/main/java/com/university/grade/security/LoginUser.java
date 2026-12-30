package com.university.grade.security;

import com.fasterxml.jackson.annotation.JsonIgnore;
import com.university.grade.entity.SysUser;
import lombok.AccessLevel;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.List;

/**
 * 登录用户：实现 Spring Security 的 UserDetails，同时作为 SecurityContext 中的 principal。
 * <p>角色映射为 ROLE_ 前缀的权限，例如 ADMIN → ROLE_ADMIN。</p>
 */
@Getter
public class LoginUser implements UserDetails {

    private final Long id;
    private final String username;

    @JsonIgnore
    private final String password;

    private final String realName;
    private final String role;
    private final String phone;
    private final String email;

    @Getter(AccessLevel.NONE)
    private final boolean enabled;

    public LoginUser(SysUser user) {
        this.id = user.getId();
        this.username = user.getUsername();
        this.password = user.getPassword();
        this.realName = user.getRealName();
        this.role = user.getRole();
        this.phone = user.getPhone();
        this.email = user.getEmail();
        this.enabled = user.getStatus() != null && user.getStatus() == 1;
    }

    /**
     * 角色 → 权限：ROLE_ADMIN / ROLE_TEACHER / ROLE_STUDENT。
     */
    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + role));
    }

    @Override
    public boolean isAccountNonExpired() {
        return true;
    }

    @Override
    public boolean isAccountNonLocked() {
        return true;
    }

    @Override
    public boolean isCredentialsNonExpired() {
        return true;
    }

    @Override
    public boolean isEnabled() {
        return enabled;
    }
}
