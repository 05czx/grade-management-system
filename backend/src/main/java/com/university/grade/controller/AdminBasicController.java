package com.university.grade.controller;

import com.university.grade.common.PageResult;
import com.university.grade.common.Result;
import com.university.grade.dto.BasicQuery;
import com.university.grade.dto.ClassSaveRequest;
import com.university.grade.dto.CourseSaveRequest;
import com.university.grade.dto.MajorSaveRequest;
import com.university.grade.dto.UserCreateRequest;
import com.university.grade.dto.UserUpdateRequest;
import com.university.grade.entity.ClassInfo;
import com.university.grade.entity.Course;
import com.university.grade.entity.Major;
import com.university.grade.service.AdminBasicService;
import com.university.grade.vo.UserVO;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * 管理员基础数据管理接口（仅 ADMIN 角色可访问）：专业 / 班级 / 课程 / 用户。
 */
@RestController
@RequestMapping("/api/admin")
@PreAuthorize("hasRole('ADMIN')")
@RequiredArgsConstructor
public class AdminBasicController {

    private final AdminBasicService adminBasicService;

    /**
     * 表单下拉选项：学院、专业、班级、教师。
     */
    @GetMapping("/basic/options")
    public Result<Map<String, Object>> options() {
        return Result.success(adminBasicService.getOptions());
    }

    // ============================== 专业 ==============================

    @GetMapping("/majors/page")
    public Result<PageResult<Major>> pageMajors(@ModelAttribute BasicQuery query) {
        return Result.success(adminBasicService.pageMajors(query));
    }

    @PostMapping("/majors")
    public Result<Major> createMajor(@Valid @RequestBody MajorSaveRequest request) {
        return Result.success("新增专业成功", adminBasicService.createMajor(request));
    }

    @PutMapping("/majors/{id}")
    public Result<Major> updateMajor(@PathVariable Long id, @Valid @RequestBody MajorSaveRequest request) {
        return Result.success("修改专业成功", adminBasicService.updateMajor(id, request));
    }

    @DeleteMapping("/majors/{id}")
    public Result<Void> deleteMajor(@PathVariable Long id) {
        adminBasicService.deleteMajor(id);
        return Result.success("删除专业成功", null);
    }

    // ============================== 班级 ==============================

    @GetMapping("/classes/page")
    public Result<PageResult<ClassInfo>> pageClasses(@ModelAttribute BasicQuery query) {
        return Result.success(adminBasicService.pageClasses(query));
    }

    @PostMapping("/classes")
    public Result<ClassInfo> createClass(@Valid @RequestBody ClassSaveRequest request) {
        return Result.success("新增班级成功", adminBasicService.createClass(request));
    }

    @PutMapping("/classes/{id}")
    public Result<ClassInfo> updateClass(@PathVariable Long id, @Valid @RequestBody ClassSaveRequest request) {
        return Result.success("修改班级成功", adminBasicService.updateClass(id, request));
    }

    @DeleteMapping("/classes/{id}")
    public Result<Void> deleteClass(@PathVariable Long id) {
        adminBasicService.deleteClass(id);
        return Result.success("删除班级成功", null);
    }

    // ============================== 课程 ==============================

    @GetMapping("/courses/page")
    public Result<PageResult<Course>> pageCourses(@ModelAttribute BasicQuery query) {
        return Result.success(adminBasicService.pageCourses(query));
    }

    @PostMapping("/courses")
    public Result<Course> createCourse(@Valid @RequestBody CourseSaveRequest request) {
        return Result.success("新增课程成功", adminBasicService.createCourse(request));
    }

    @PutMapping("/courses/{id}")
    public Result<Course> updateCourse(@PathVariable Long id, @Valid @RequestBody CourseSaveRequest request) {
        return Result.success("修改课程成功", adminBasicService.updateCourse(id, request));
    }

    @DeleteMapping("/courses/{id}")
    public Result<Void> deleteCourse(@PathVariable Long id) {
        adminBasicService.deleteCourse(id);
        return Result.success("删除课程成功", null);
    }

    // ============================== 用户 ==============================

    @GetMapping("/users/page")
    public Result<PageResult<UserVO>> pageUsers(@ModelAttribute BasicQuery query) {
        return Result.success(adminBasicService.pageUsers(query));
    }

    @PostMapping("/users")
    public Result<UserVO> createUser(@Valid @RequestBody UserCreateRequest request) {
        return Result.success("新增用户成功", adminBasicService.createUser(request));
    }

    @PutMapping("/users/{id}")
    public Result<UserVO> updateUser(@PathVariable Long id, @Valid @RequestBody UserUpdateRequest request) {
        return Result.success("修改用户成功", adminBasicService.updateUser(id, request));
    }

    @PutMapping("/users/{id}/reset-password")
    public Result<Void> resetPassword(@PathVariable Long id) {
        adminBasicService.resetPassword(id);
        return Result.success("密码已重置为 123456", null);
    }
}
