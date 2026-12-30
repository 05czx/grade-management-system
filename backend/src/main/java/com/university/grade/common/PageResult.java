package com.university.grade.common;

import com.baomidou.mybatisplus.core.metadata.IPage;

import java.util.List;

/**
 * 统一分页响应结构。
 *
 * @param records  当前页数据
 * @param total    总记录数
 * @param pageNum  当前页码
 * @param pageSize 每页条数
 * @param pages    总页数
 */
public record PageResult<T>(List<T> records, long total, long pageNum, long pageSize, long pages) {

    public static <T> PageResult<T> of(IPage<T> page) {
        return new PageResult<>(page.getRecords(), page.getTotal(), page.getCurrent(), page.getSize(), page.getPages());
    }
}
