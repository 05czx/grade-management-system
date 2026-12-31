package com.university.grade.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.university.grade.dto.GradeQuery;
import com.university.grade.entity.Grade;
import com.university.grade.vo.GradePageVO;
import com.university.grade.vo.GradeStatisticsVO;
import com.university.grade.vo.StudentOptionVO;
import com.university.grade.vo.StudentTranscriptVO;
import com.university.grade.vo.TeacherGradeStudentVO;
import com.university.grade.vo.TeachingClassStatisticsVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * 成绩表 Mapper（包含多表关联查询）。
 */
public interface GradeMapper extends BaseMapper<Grade> {

    /**
     * 查询教学班的学生名单（按选课记录），并左连接成绩；未录入成绩的学生成绩字段为 null。
     */
    List<TeacherGradeStudentVO> selectStudentsByTeachingClass(@Param("teachingClassId") Long teachingClassId);

    /**
     * 查询可添加到教学班的学生（在读且尚未选该教学班），支持学号/姓名关键字。
     */
    List<StudentOptionVO> selectAvailableStudents(@Param("teachingClassId") Long teachingClassId,
                                                  @Param("keyword") String keyword);

    /**
     * 管理员多条件分页查询成绩。
     */
    IPage<GradePageVO> selectAdminGradePage(Page<GradePageVO> page, @Param("q") GradeQuery query);

    /**
     * 管理员多条件查询成绩明细（不分页，用于导出）。
     */
    List<GradePageVO> selectAdminGradeList(@Param("q") GradeQuery query);

    /**
     * 学生成绩单：仅查询审核通过的成绩，可按学期筛选。
     */
    List<StudentTranscriptVO> selectStudentTranscript(@Param("studentId") Long studentId,
                                                      @Param("semesterId") Long semesterId);

    /**
     * 管理员成绩总览统计（仅统计审核通过的成绩）。
     */
    GradeStatisticsVO selectGradeStatistics(@Param("q") GradeQuery query);

    /**
     * 按教学班汇总的统计（仅统计审核通过的成绩）。
     */
    List<TeachingClassStatisticsVO> selectTeachingClassStatistics(@Param("q") GradeQuery query);
}
