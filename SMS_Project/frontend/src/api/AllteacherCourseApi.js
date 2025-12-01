/**
 * @fileoverview 教师授课课程查询的 API 模块。
 * 包含根据学期和搜索关键词查询课程列表的函数。
 */

// --- API 配置 ---
const API_BASE_URL = 'http://localhost:8000/api';
// 对应后端 urls.py 中的路径: path('super/all-courses/', ...)
const TEACHER_COURSE_LIST_ENDPOINT = '/super/all-courses/'; 

/**
 * 查询教师授课课程列表。
 *
 * @param {string} term - 选定的学期，空字符串表示所有学期。
 * @param {string} search - 搜索关键词 (教师ID/姓名或课程名称)。
 * @returns {Promise<Array>} - 包含课程对象的数组。
 * @throws {Error} 如果 API 调用失败或数据结构不正确。
 */
export async function fetchTeacherCourses(term = '', search = '') {
    // 1. 构建查询参数
    const params = new URLSearchParams();
    if (term) {
        params.append('term', term);
    }
    if (search) {
        params.append('search', search);
    }

    // 2. 构造完整的 URL
    const queryString = params.toString();
    const url = `${API_BASE_URL}${TEACHER_COURSE_LIST_ENDPOINT}${queryString ? '?' + queryString : ''}`;

    console.log(`Fetching teacher courses from: ${url}`);

    let response;
    let data;

    try {
        response = await fetch(url, {
            method: 'GET',
            headers: {
                
            },
            // 🚀 关键修正：确保在 Session 认证模式下发送 Cookie (解决 401/403)
            credentials: 'include' 
        });
    } catch (e) {
        // 捕获网络连接错误 (如服务器未运行或连接拒绝)
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }

    // 3. 检查响应状态 (非 2xx)
    if (!response.ok) {
        try {
            // 尝试解析错误详情
            data = await response.json();
            // 修正原始代码中的错误处理，确保能捕获 data.detail
            const errorMessage = data.message || data.detail || `请求失败，状态码: ${response.status}`;
            throw new Error(errorMessage);
        } catch {
            // 如果解析 JSON 失败
            throw new Error(`请求失败，状态码: ${response.status} (${response.statusText})`);
        }
    }

    // 4. 成功响应处理
    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但数据格式错误（非 JSON）。');
    }

    // 5. 校验数据结构：确保返回的 data 中包含 'courses' 数组字段
    if (data && Array.isArray(data.courses)) {
        console.log(`Successfully retrieved ${data.courses.length} courses.`);
        return data.courses; // 返回课程数组给 Vue 组件
    } else {
        // 修正原始代码中的 console.error 语法错误
        console.error('API returned course list data in an unexpected format:', data);
        throw new Error('获取到的课程列表数据结构不正确，缺少 courses 字段。');
    }
}