package com.university.grade.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.university.grade.entity.TeachingClass;
import com.university.grade.vo.TeacherTeachingClassVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * 教学班表 Mapper。
 */
public interface TeachingClassMapper extends BaseMapper<TeachingClass> {

    /**
     * 查询某教师所授教学班列表（可按学期筛选），并附带选课与成绩审核进度统计。
     */
    List<TeacherTeachingClassVO> selectTeacherTeachingClasses(@Param("teacherId") Long teacherId,
                                                              @Param("semesterId") Long semesterId);
}
