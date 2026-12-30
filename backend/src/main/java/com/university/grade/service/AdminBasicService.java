package com.university.grade.service;

import com.university.grade.common.PageResult;
import com.university.grade.dto.BasicQuery;
import com.university.grade.dto.ClassSaveRequest;
import com.university.grade.dto.CourseSaveRequest;
import com.university.grade.dto.MajorSaveRequest;
import com.university.grade.dto.UserCreateRequest;
import com.university.grade.dto.UserUpdateRequest;
import com.university.grade.entity.ClassInfo;
import com.university.grade.entity.Course;
import com.university.grade.entity.Major;
import com.university.grade.vo.UserVO;

import java.util.Map;

/**
 * 管理员基础数据管理服务（专业 / 班级 / 课程 / 用户）。
 */
public interface AdminBasicService {

    // ---------- 专业 ----------
    PageResult<Major> pageMajors(BasicQuery query);
    Major createMajor(MajorSaveRequest request);
    Major updateMajor(Long id, MajorSaveRequest request);
    void deleteMajor(Long id);

    // ---------- 班级 ----------
    PageResult<ClassInfo> pageClasses(BasicQuery query);
    ClassInfo createClass(ClassSaveRequest request);
    ClassInfo updateClass(Long id, ClassSaveRequest request);
    void deleteClass(Long id);

    // ---------- 课程 ----------
    PageResult<Course> pageCourses(BasicQuery query);
    Course createCourse(CourseSaveRequest request);
    Course updateCourse(Long id, CourseSaveRequest request);
    void deleteCourse(Long id);

    // ---------- 用户 ----------
    PageResult<UserVO> pageUsers(BasicQuery query);
    UserVO createUser(UserCreateRequest request);
    UserVO updateUser(Long id, UserUpdateRequest request);
    void resetPassword(Long id);

    // ---------- 表单下拉选项 ----------
    Map<String, Object> getOptions();
}
