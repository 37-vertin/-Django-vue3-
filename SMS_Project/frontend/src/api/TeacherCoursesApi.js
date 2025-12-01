/**
 * @fileoverview 教师课程列表查询的 API 模块。
 * 用于获取当前登录教师可管理的所有课程。
 */

const API_BASE_URL = 'http://localhost:8000/api';
// 假设这是教师获取自己所授课程列表的接口
const TEACHER_COURSES_ENDPOINT = 'teacher/my-courses/'; 

/**
 * 获取当前登录教师所教授的所有课程列表。
 *
 * @param {string} teacherId - 教师工号 (用于后端鉴权和查询)。
 * @returns {Promise<Array>} - 包含课程对象的数组。
 * @throws {Error} 如果 API 调用失败。
 */
export async function fetchTeacherCoursesList(teacherId) {
    if (!teacherId) {
        throw new Error('Teacher ID is required to fetch the course list.');
    }
    
    // 假设后端接口需要通过查询参数或Token来识别教师
    const url = `${API_BASE_URL}/${TEACHER_COURSES_ENDPOINT}?teacherId=${encodeURIComponent(teacherId)}`;

    console.log(`Fetching courses list for teacher: ${teacherId}`);

    let response;
    let data;

    try {
        response = await fetch(url, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                // 📢 实际项目中应在此处添加 Token
            },
        });
    } catch (e) {
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }

    if (!response.ok) {
        try {
            data = await response.json();
            throw new Error(data.message || `请求课程列表失败，状态码: ${response.status}`);
        } catch {
            throw new Error(`请求课程列表失败，状态码: ${response.status} (${response.statusText})`);
        }
    }

    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但课程列表数据格式错误（非 JSON）。');
    }

    // 假设后端返回一个包含 'courses' 数组的对象，且课程对象结构与前端 mock 匹配
    // 预期结构: {id: 'C1001', code: 'CS101', name: '数据结构', term: '2024秋季', teacher: '李明'}
    if (data && Array.isArray(data.courses)) {
        return data.courses; 
    } else {
        return []; // 避免组件接收非数组数据
    }
}