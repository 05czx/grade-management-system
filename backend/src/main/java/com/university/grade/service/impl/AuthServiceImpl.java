package com.university.grade.service.impl;

import com.university.grade.common.exception.BusinessException;
import com.university.grade.config.JwtProperties;
import com.university.grade.dto.LoginRequest;
import com.university.grade.dto.LoginResponse;
import com.university.grade.dto.UserInfoDTO;
import com.university.grade.entity.SysUser;
import com.university.grade.mapper.SysUserMapper;
import com.university.grade.security.LoginUser;
import com.university.grade.service.AuthService;
import com.university.grade.utils.JwtUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.DisabledException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.AuthenticationException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

/**
 * 认证服务实现：
 * <ul>
 *   <li>登录：交给 AuthenticationManager（DaoAuthenticationProvider）完成用户加载与 BCrypt 密码校验；</li>
 *   <li>校验通过后签发 JWT，并更新最后登录时间；</li>
 *   <li>当前用户查询：根据 JWT 中的用户 ID 查询最新用户信息。</li>
 * </ul>
 */
@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    private final AuthenticationManager authenticationManager;
    private final SysUserMapper sysUserMapper;
    private final JwtUtils jwtUtils;
    private final JwtProperties jwtProperties;

    @Override
    @Transactional
    public LoginResponse login(LoginRequest request) {
        Authentication authentication;
        try {
            authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(request.username().trim(), request.password()));
        } catch (DisabledException e) {
            throw new BusinessException(403, "账号已被禁用，请联系管理员");
        } catch (AuthenticationException e) {
            throw new BusinessException(401, "用户名或密码错误");
        }

        LoginUser loginUser = (LoginUser) authentication.getPrincipal();

        // 更新最后登录时间
        SysUser update = new SysUser();
        update.setId(loginUser.getId());
        update.setLastLoginTime(LocalDateTime.now());
        sysUserMapper.updateById(update);

        String token = jwtUtils.generateToken(
                loginUser.getId(), loginUser.getUsername(), loginUser.getRealName(), loginUser.getRole());
        UserInfoDTO userInfo = new UserInfoDTO(
                loginUser.getId(), loginUser.getUsername(), loginUser.getRealName(), loginUser.getRole(),
                loginUser.getPhone(), loginUser.getEmail());
        return new LoginResponse(token, jwtProperties.prefix().trim(), jwtUtils.getExpiration(), userInfo);
    }

    @Override
    public UserInfoDTO currentUser(Long userId) {
        SysUser user = sysUserMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException(401, "用户不存在，请重新登录");
        }
        return UserInfoDTO.from(user);
    }
}
