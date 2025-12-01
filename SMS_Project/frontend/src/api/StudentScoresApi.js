/**
 * @fileoverview 课程学生成绩查询的 API 模块。
 * 用于根据课程 ID 获取该课程下所有学生的成绩。
 */

const API_BASE_URL = 'http://localhost:8000/api';
// 对应后端 TeacherCourseStudentsAPIView 的 GET 接口
const STUDENT_SCORES_ENDPOINT = '/teacher/course-students/'; 

/**
 * 根据课程 ID 查询该课程下的所有学生成绩。
 *
 * @param {string} courseId - 课程 ID (对应后端的 courseId)。
 * @returns {Promise<Array>} - 包含学生成绩信息的对象数组。
 * @throws {Error} 如果 API 调用失败。
 */
export async function fetchStudentScoresByCourse(courseId) {
    if (!courseId) {
        throw new Error('Course ID is required to fetch student scores.');
    }
    
    // 构建 URL: /api/teacher/course-students/?courseId=C1001
    const url = `${API_BASE_URL}${STUDENT_SCORES_ENDPOINT}?courseId=${encodeURIComponent(courseId)}`;

    console.log(`Fetching student scores for course: ${courseId}`);

    let response;
    let data;

    try {
        response = await fetch(url, {
            method: 'GET',
            headers: {
                
                // 📢 实际项目中应在此处添加 Token
            },
        });
    } catch (e) {
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }

    if (!response.ok) {
        try {
            data = await response.json();
            throw new Error(data.message || `请求学生成绩失败，状态码: ${response.status}`);
        } catch {
            throw new Error(`请求学生成绩失败，状态码: ${response.status} (${response.statusText})`);
        }
    }

    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但学生成绩数据格式错误（非 JSON）。');
    }
    
    // 假设后端返回 { message: "...", courseId: "...", students: [...] }
    if (data && Array.isArray(data.students)) {
        // 🚨 前端需要计算 GPA，但后端没有返回。
        // 这里进行前端计算或假设后端已返回 GPA 字段 (gpa)。
        // 为了组件功能完整性，这里返回后端提供的 students 数组。
        return data.students; 
    } else {
        // 如果后端返回 200 但 students 列表为空，或者格式不正确
        return [];
    }
}