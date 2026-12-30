package com.university.grade.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.university.grade.common.PageResult;
import com.university.grade.common.exception.BusinessException;
import com.university.grade.dto.BasicQuery;
import com.university.grade.dto.ClassSaveRequest;
import com.university.grade.dto.CourseSaveRequest;
import com.university.grade.dto.MajorSaveRequest;
import com.university.grade.dto.UserCreateRequest;
import com.university.grade.dto.UserUpdateRequest;
import com.university.grade.entity.ClassInfo;
import com.university.grade.entity.College;
import com.university.grade.entity.Course;
import com.university.grade.entity.Major;
import com.university.grade.entity.Student;
import com.university.grade.entity.SysUser;
import com.university.grade.entity.Teacher;
import com.university.grade.entity.TeachingClass;
import com.university.grade.entity.TeachingClassClass;
import com.university.grade.mapper.ClassInfoMapper;
import com.university.grade.mapper.CollegeMapper;
import com.university.grade.mapper.CourseMapper;
import com.university.grade.mapper.MajorMapper;
import com.university.grade.mapper.StudentMapper;
import com.university.grade.mapper.SysUserMapper;
import com.university.grade.mapper.TeacherMapper;
import com.university.grade.mapper.TeachingClassClassMapper;
import com.university.grade.mapper.TeachingClassMapper;
import com.university.grade.service.AdminBasicService;
import com.university.grade.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * 基础数据管理实现：专业 / 班级 / 课程 / 用户。
 */
@Service
@RequiredArgsConstructor
public class AdminBasicServiceImpl implements AdminBasicService {

    private final CollegeMapper collegeMapper;
    private final MajorMapper majorMapper;
    private final ClassInfoMapper classInfoMapper;
    private final CourseMapper courseMapper;
    private final SysUserMapper sysUserMapper;
    private final TeacherMapper teacherMapper;
    private final StudentMapper studentMapper;
    private final TeachingClassMapper teachingClassMapper;
    private final TeachingClassClassMapper teachingClassClassMapper;
    private final PasswordEncoder passwordEncoder;

    // ============================== 专业 ==============================

    @Override
    public PageResult<Major> pageMajors(BasicQuery query) {
        BasicQuery q = normalize(query);
        LambdaQueryWrapper<Major> wrapper = Wrappers.<Major>lambdaQuery()
                .eq(q.getCollegeId() != null, Major::getCollegeId, q.getCollegeId())
                .and(q.getKeyword() != null, w -> w.like(Major::getMajorCode, q.getKeyword())
                        .or().like(Major::getMajorName, q.getKeyword()))
                .orderByAsc(Major::getId);
        Page<Major> page = majorMapper.selectPage(new Page<>(q.getPageNum(), q.getPageSize()), wrapper);
        return PageResult.of(page);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Major createMajor(MajorSaveRequest request) {
        String code = request.majorCode().trim();
        if (majorMapper.selectCount(Wrappers.<Major>lambdaQuery().eq(Major::getMajorCode, code)) > 0) {
            throw new BusinessException("专业代码已存在：" + code);
        }
        if (collegeMapper.selectById(request.collegeId()) == null) {
            throw new BusinessException("所属学院不存在");
        }
        Major major = new Major();
        major.setMajorCode(code);
        major.setMajorName(request.majorName().trim());
        major.setCollegeId(request.collegeId());
        major.setDuration(request.duration());
        major.setStatus(request.status() == null ? 1 : request.status());
        majorMapper.insert(major);
        return majorMapper.selectById(major.getId());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Major updateMajor(Long id, MajorSaveRequest request) {
        Major major = majorMapper.selectById(id);
        if (major == null) {
            throw new BusinessException(404, "专业不存在");
        }
        String code = request.majorCode().trim();
        if (majorMapper.selectCount(Wrappers.<Major>lambdaQuery()
                .eq(Major::getMajorCode, code).ne(Major::getId, id)) > 0) {
            throw new BusinessException("专业代码已存在：" + code);
        }
        if (collegeMapper.selectById(request.collegeId()) == null) {
            throw new BusinessException("所属学院不存在");
        }
        major.setMajorCode(code);
        major.setMajorName(request.majorName().trim());
        major.setCollegeId(request.collegeId());
        major.setDuration(request.duration());
        if (request.status() != null) {
            major.setStatus(request.status());
        }
        majorMapper.updateById(major);
        return majorMapper.selectById(id);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteMajor(Long id) {
        if (majorMapper.selectById(id) == null) {
            throw new BusinessException(404, "专业不存在");
        }
        long classCount = classInfoMapper.selectCount(Wrappers.<ClassInfo>lambdaQuery().eq(ClassInfo::getMajorId, id));
        if (classCount > 0) {
            throw new BusinessException("该专业下还有 " + classCount + " 个班级，请先删除或调整班级");
        }
        majorMapper.deleteById(id);
    }

    // ============================== 班级 ==============================

    @Override
    public PageResult<ClassInfo> pageClasses(BasicQuery query) {
        BasicQuery q = normalize(query);
        LambdaQueryWrapper<ClassInfo> wrapper = Wrappers.<ClassInfo>lambdaQuery()
                .eq(q.getMajorId() != null, ClassInfo::getMajorId, q.getMajorId())
                .and(q.getKeyword() != null, w -> w.like(ClassInfo::getClassCode, q.getKeyword())
                        .or().like(ClassInfo::getClassName, q.getKeyword()))
                .orderByAsc(ClassInfo::getId);
        Page<ClassInfo> page = classInfoMapper.selectPage(new Page<>(q.getPageNum(), q.getPageSize()), wrapper);
        return PageResult.of(page);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ClassInfo createClass(ClassSaveRequest request) {
        String code = request.classCode().trim();
        if (classInfoMapper.selectCount(Wrappers.<ClassInfo>lambdaQuery().eq(ClassInfo::getClassCode, code)) > 0) {
            throw new BusinessException("班级编号已存在：" + code);
        }
        checkClassUnique(request.majorId(), request.gradeYear(), request.classNo(), null);
        if (majorMapper.selectById(request.majorId()) == null) {
            throw new BusinessException("所属专业不存在");
        }
        if (request.headTeacherId() != null && teacherMapper.selectById(request.headTeacherId()) == null) {
            throw new BusinessException("班主任不存在");
        }
        ClassInfo clazz = new ClassInfo();
        clazz.setClassCode(code);
        clazz.setClassName(request.className().trim());
        clazz.setMajorId(request.majorId());
        clazz.setGradeYear(request.gradeYear());
        clazz.setClassNo(request.classNo());
        clazz.setHeadTeacherId(request.headTeacherId());
        clazz.setStatus(request.status() == null ? 1 : request.status());
        clazz.setRemark(request.remark());
        classInfoMapper.insert(clazz);
        return classInfoMapper.selectById(clazz.getId());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ClassInfo updateClass(Long id, ClassSaveRequest request) {
        ClassInfo clazz = classInfoMapper.selectById(id);
        if (clazz == null) {
            throw new BusinessException(404, "班级不存在");
        }
        String code = request.classCode().trim();
        if (classInfoMapper.selectCount(Wrappers.<ClassInfo>lambdaQuery()
                .eq(ClassInfo::getClassCode, code).ne(ClassInfo::getId, id)) > 0) {
            throw new BusinessException("班级编号已存在：" + code);
        }
        checkClassUnique(request.majorId(), request.gradeYear(), request.classNo(), id);
        if (majorMapper.selectById(request.majorId()) == null) {
            throw new BusinessException("所属专业不存在");
        }
        if (request.headTeacherId() != null && teacherMapper.selectById(request.headTeacherId()) == null) {
            throw new BusinessException("班主任不存在");
        }
        clazz.setClassCode(code);
        clazz.setClassName(request.className().trim());
        clazz.setMajorId(request.majorId());
        clazz.setGradeYear(request.gradeYear());
        clazz.setClassNo(request.classNo());
        clazz.setHeadTeacherId(request.headTeacherId());
        if (request.status() != null) {
            clazz.setStatus(request.status());
        }
        clazz.setRemark(request.remark());
        classInfoMapper.updateById(clazz);
        return classInfoMapper.selectById(id);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteClass(Long id) {
        if (classInfoMapper.selectById(id) == null) {
            throw new BusinessException(404, "班级不存在");
        }
        long studentCount = studentMapper.selectCount(Wrappers.<Student>lambdaQuery().eq(Student::getClassId, id));
        if (studentCount > 0) {
            throw new BusinessException("该班级下还有 " + studentCount + " 名学生，无法删除");
        }
        long refCount = teachingClassClassMapper.selectCount(Wrappers.<TeachingClassClass>lambdaQuery()
                .eq(TeachingClassClass::getClassId, id));
        if (refCount > 0) {
            throw new BusinessException("该班级已被教学班引用，无法删除");
        }
        classInfoMapper.deleteById(id);
    }

    private void checkClassUnique(Long majorId, Integer gradeYear, Integer classNo, Long excludeId) {
        long count = classInfoMapper.selectCount(Wrappers.<ClassInfo>lambdaQuery()
                .eq(ClassInfo::getMajorId, majorId)
                .eq(ClassInfo::getGradeYear, gradeYear)
                .eq(ClassInfo::getClassNo, classNo)
                .ne(excludeId != null, ClassInfo::getId, excludeId));
        if (count > 0) {
            throw new BusinessException("该专业同一年级已存在序号为 " + classNo + " 的班级");
        }
    }

    // ============================== 课程 ==============================

    @Override
    public PageResult<Course> pageCourses(BasicQuery query) {
        BasicQuery q = normalize(query);
        LambdaQueryWrapper<Course> wrapper = Wrappers.<Course>lambdaQuery()
                .eq(q.getCollegeId() != null, Course::getCollegeId, q.getCollegeId())
                .and(q.getKeyword() != null, w -> w.like(Course::getCourseCode, q.getKeyword())
                        .or().like(Course::getCourseName, q.getKeyword()))
                .orderByAsc(Course::getId);
        Page<Course> page = courseMapper.selectPage(new Page<>(q.getPageNum(), q.getPageSize()), wrapper);
        return PageResult.of(page);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Course createCourse(CourseSaveRequest request) {
        String code = request.courseCode().trim();
        if (courseMapper.selectCount(Wrappers.<Course>lambdaQuery().eq(Course::getCourseCode, code)) > 0) {
            throw new BusinessException("课程编号已存在：" + code);
        }
        validateCourse(request);
        Course course = new Course();
        course.setCourseCode(code);
        course.setCourseName(request.courseName().trim());
        course.setCollegeId(request.collegeId());
        course.setCourseType(request.courseType());
        course.setCredit(request.credit());
        course.setTotalHours(request.totalHours());
        course.setAssessmentType(request.assessmentType());
        course.setDescription(request.description());
        course.setStatus(request.status() == null ? 1 : request.status());
        courseMapper.insert(course);
        return courseMapper.selectById(course.getId());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Course updateCourse(Long id, CourseSaveRequest request) {
        Course course = courseMapper.selectById(id);
        if (course == null) {
            throw new BusinessException(404, "课程不存在");
        }
        String code = request.courseCode().trim();
        if (courseMapper.selectCount(Wrappers.<Course>lambdaQuery()
                .eq(Course::getCourseCode, code).ne(Course::getId, id)) > 0) {
            throw new BusinessException("课程编号已存在：" + code);
        }
        validateCourse(request);
        course.setCourseCode(code);
        course.setCourseName(request.courseName().trim());
        course.setCollegeId(request.collegeId());
        course.setCourseType(request.courseType());
        course.setCredit(request.credit());
        course.setTotalHours(request.totalHours());
        course.setAssessmentType(request.assessmentType());
        course.setDescription(request.description());
        if (request.status() != null) {
            course.setStatus(request.status());
        }
        courseMapper.updateById(course);
        return courseMapper.selectById(id);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteCourse(Long id) {
        if (courseMapper.selectById(id) == null) {
            throw new BusinessException(404, "课程不存在");
        }
        long tcCount = teachingClassMapper.selectCount(Wrappers.<TeachingClass>lambdaQuery()
                .eq(TeachingClass::getCourseId, id));
        if (tcCount > 0) {
            throw new BusinessException("该课程已开设 " + tcCount + " 个教学班，无法删除");
        }
        courseMapper.deleteById(id);
    }

    private void validateCourse(CourseSaveRequest request) {
        if (collegeMapper.selectById(request.collegeId()) == null) {
            throw new BusinessException("开课学院不存在");
        }
        if (request.courseType() == null || (request.courseType() != 1 && request.courseType() != 2)) {
            throw new BusinessException("课程性质只能为 1-必修 或 2-选修");
        }
        if (request.assessmentType() == null || (request.assessmentType() != 1 && request.assessmentType() != 2)) {
            throw new BusinessException("考核方式只能为 1-考试 或 2-考查");
        }
    }

    // ============================== 用户 ==============================

    @Override
    public PageResult<UserVO> pageUsers(BasicQuery query) {
        BasicQuery q = normalize(query);
        LambdaQueryWrapper<SysUser> wrapper = Wrappers.<SysUser>lambdaQuery()
                .eq(q.getRole() != null, SysUser::getRole, q.getRole())
                .eq(q.getStatus() != null, SysUser::getStatus, q.getStatus())
                .and(q.getKeyword() != null, w -> w.like(SysUser::getUsername, q.getKeyword())
                        .or().like(SysUser::getRealName, q.getKeyword()))
                .orderByAsc(SysUser::getId);
        Page<SysUser> page = sysUserMapper.selectPage(new Page<>(q.getPageNum(), q.getPageSize()), wrapper);
        Page<UserVO> voPage = new Page<>(page.getCurrent(), page.getSize(), page.getTotal());
        voPage.setRecords(page.getRecords().stream().map(AdminBasicServiceImpl::toUserVO).toList());
        return PageResult.of(voPage);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public UserVO createUser(UserCreateRequest request) {
        String role = request.role().trim().toUpperCase(Locale.ROOT);
        if (!List.of("ADMIN", "TEACHER", "STUDENT").contains(role)) {
            throw new BusinessException("角色只能为 ADMIN、TEACHER 或 STUDENT");
        }
        String username = request.username().trim();
        if (sysUserMapper.selectCount(Wrappers.<SysUser>lambdaQuery().eq(SysUser::getUsername, username)) > 0) {
            throw new BusinessException("登录账号已存在：" + username);
        }

        Teacher teacherProfile = null;
        Student studentProfile = null;
        if ("TEACHER".equals(role)) {
            if (request.collegeId() == null) {
                throw new BusinessException("教师账号必须选择所属学院");
            }
            if (collegeMapper.selectById(request.collegeId()) == null) {
                throw new BusinessException("所属学院不存在");
            }
            String teacherNo = StringUtils.hasText(request.teacherNo()) ? request.teacherNo().trim() : username;
            if (teacherMapper.selectCount(Wrappers.<Teacher>lambdaQuery().eq(Teacher::getTeacherNo, teacherNo)) > 0) {
                throw new BusinessException("教师工号已存在：" + teacherNo);
            }
            teacherProfile = new Teacher();
            teacherProfile.setTeacherNo(teacherNo);
            teacherProfile.setCollegeId(request.collegeId());
            teacherProfile.setTitle(request.title());
            teacherProfile.setStatus(1);
        } else if ("STUDENT".equals(role)) {
            if (request.classId() == null) {
                throw new BusinessException("学生账号必须选择所属班级");
            }
            ClassInfo clazz = classInfoMapper.selectById(request.classId());
            if (clazz == null) {
                throw new BusinessException("所属班级不存在");
            }
            String studentNo = StringUtils.hasText(request.studentNo()) ? request.studentNo().trim() : username;
            if (studentMapper.selectCount(Wrappers.<Student>lambdaQuery().eq(Student::getStudentNo, studentNo)) > 0) {
                throw new BusinessException("学号已存在：" + studentNo);
            }
            studentProfile = new Student();
            studentProfile.setStudentNo(studentNo);
            studentProfile.setClassId(request.classId());
            studentProfile.setEnrollYear(request.enrollYear() != null ? request.enrollYear() : clazz.getGradeYear());
            studentProfile.setStatus(1);
        }

        String rawPassword = StringUtils.hasText(request.password()) ? request.password() : "123456";
        SysUser user = new SysUser();
        user.setUsername(username);
        user.setPassword(passwordEncoder.encode(rawPassword));
        user.setRealName(request.realName().trim());
        user.setRole(role);
        user.setGender(request.gender() == null ? 0 : request.gender());
        user.setPhone(request.phone());
        user.setEmail(request.email());
        user.setStatus(request.status() == null ? 1 : request.status());
        sysUserMapper.insert(user);

        if (teacherProfile != null) {
            teacherProfile.setUserId(user.getId());
            teacherMapper.insert(teacherProfile);
        }
        if (studentProfile != null) {
            studentProfile.setUserId(user.getId());
            studentMapper.insert(studentProfile);
        }
        return toUserVO(sysUserMapper.selectById(user.getId()));
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public UserVO updateUser(Long id, UserUpdateRequest request) {
        SysUser user = sysUserMapper.selectById(id);
        if (user == null) {
            throw new BusinessException(404, "用户不存在");
        }
        Integer gender = request.gender() == null ? (user.getGender() == null ? 0 : user.getGender()) : request.gender();
        Integer status = request.status() == null ? user.getStatus() : request.status();
        sysUserMapper.update(null, Wrappers.<SysUser>lambdaUpdate()
                .eq(SysUser::getId, id)
                .set(SysUser::getRealName, request.realName().trim())
                .set(SysUser::getGender, gender)
                .set(SysUser::getPhone, request.phone())
                .set(SysUser::getEmail, request.email())
                .set(SysUser::getStatus, status));
        return toUserVO(sysUserMapper.selectById(id));
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void resetPassword(Long id) {
        if (sysUserMapper.selectById(id) == null) {
            throw new BusinessException(404, "用户不存在");
        }
        sysUserMapper.update(null, Wrappers.<SysUser>lambdaUpdate()
                .eq(SysUser::getId, id)
                .set(SysUser::getPassword, passwordEncoder.encode("123456")));
    }

    // ============================== 选项 ==============================

    @Override
    public Map<String, Object> getOptions() {
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("colleges", collegeMapper.selectList(Wrappers.<College>lambdaQuery().orderByAsc(College::getId))
                .stream()
                .map(c -> Map.<String, Object>of("id", c.getId(), "code", c.getCollegeCode(),
                        "name", c.getCollegeName(), "status", c.getStatus()))
                .toList());
        result.put("majors", majorMapper.selectList(Wrappers.<Major>lambdaQuery().orderByAsc(Major::getId))
                .stream()
                .map(m -> Map.<String, Object>of("id", m.getId(), "code", m.getMajorCode(),
                        "name", m.getMajorName(), "collegeId", m.getCollegeId(),
                        "duration", m.getDuration(), "status", m.getStatus()))
                .toList());
        result.put("classes", classInfoMapper.selectList(Wrappers.<ClassInfo>lambdaQuery().orderByAsc(ClassInfo::getId))
                .stream()
                .map(c -> Map.<String, Object>of("id", c.getId(), "code", c.getClassCode(),
                        "name", c.getClassName(), "majorId", c.getMajorId(),
                        "gradeYear", c.getGradeYear(), "classNo", c.getClassNo(), "status", c.getStatus()))
                .toList());

        List<Teacher> teachers = teacherMapper.selectList(Wrappers.<Teacher>lambdaQuery().orderByAsc(Teacher::getId));
        Map<Long, SysUser> userMap = new HashMap<>();
        if (!teachers.isEmpty()) {
            for (SysUser u : sysUserMapper.selectByIds(teachers.stream().map(Teacher::getUserId).toList())) {
                userMap.put(u.getId(), u);
            }
        }
        result.put("teachers", teachers.stream().map(t -> {
            SysUser u = userMap.get(t.getUserId());
            return Map.<String, Object>of(
                    "id", t.getId(),
                    "code", t.getTeacherNo(),
                    "name", u == null ? "" : u.getRealName(),
                    "collegeId", t.getCollegeId());
        }).toList());
        return result;
    }

    private static UserVO toUserVO(SysUser user) {
        UserVO vo = new UserVO();
        vo.setId(user.getId());
        vo.setUsername(user.getUsername());
        vo.setRealName(user.getRealName());
        vo.setRole(user.getRole());
        vo.setGender(user.getGender());
        vo.setPhone(user.getPhone());
        vo.setEmail(user.getEmail());
        vo.setStatus(user.getStatus());
        vo.setLastLoginTime(user.getLastLoginTime());
        vo.setCreatedAt(user.getCreatedAt());
        return vo;
    }

    private static BasicQuery normalize(BasicQuery query) {
        BasicQuery q = query == null ? new BasicQuery() : query;
        if (q.getPageNum() == null || q.getPageNum() < 1) {
            q.setPageNum(1);
        }
        if (q.getPageSize() == null || q.getPageSize() < 1) {
            q.setPageSize(10);
        }
        if (q.getPageSize() > 100) {
            q.setPageSize(100);
        }
        if (q.getKeyword() != null) {
            String keyword = q.getKeyword().trim();
            q.setKeyword(keyword.isEmpty() ? null : keyword);
        }
        if (q.getRole() != null) {
            String role = q.getRole().trim().toUpperCase(Locale.ROOT);
            q.setRole(role.isEmpty() ? null : role);
        }
        return q;
    }
}
