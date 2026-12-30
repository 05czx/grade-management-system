package com.university.grade.controller;

import com.university.grade.common.Result;
import com.university.grade.dto.LoginRequest;
import com.university.grade.dto.LoginResponse;
import com.university.grade.dto.UserInfoDTO;
import com.university.grade.security.LoginUser;
import com.university.grade.service.AuthService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * 认证接口：登录、获取当前用户、退出登录。
 */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @PostMapping("/login")
    public Result<LoginResponse> login(@Valid @RequestBody LoginRequest request) {
        return Result.success("登录成功", authService.login(request));
    }

    @GetMapping("/me")
    public Result<UserInfoDTO> currentUser(@AuthenticationPrincipal LoginUser loginUser) {
        return Result.success(authService.currentUser(loginUser.getId()));
    }

    /**
     * 无状态 JWT 认证下，退出登录由前端删除本地令牌即可，这里返回成功提示。
     */
    @PostMapping("/logout")
    public Result<Void> logout() {
        return Result.success();
    }
}
