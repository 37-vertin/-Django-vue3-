// src/api/teacherInfoApi.js

/**
 * @fileoverview 教师个人信息查询的 API 模块。
 * 包含根据工号查询教师详细信息的函数。
 */

// --- API 配置 ---
// 保持与之前示例相同的配置
const API_BASE_URL = 'http://localhost:8000/api';
const TEACHER_INFO_ENDPOINT = '/teacher/info/';

/**
 * 根据教师工号 (teacherId) 查询其详细个人信息。
 * 对应后端视图: get_teacher_info_view (基于工号查询特定教师)
 *
 * @param {string} teacherId - 教师工号 (employeeId)。
 * @returns {Promise<Object>} - 包含教师信息的对象。
 * @throws {Error} 如果 API 调用失败或返回非 2xx 状态码。
 */
export async function fetchTeacherInfoByEmployeeId(teacherId) {
    if (!teacherId || typeof teacherId !== 'string' || teacherId.trim() === '') {
        throw new Error('Teacher ID is required for querying teacher information.');
    }

    // 构建带查询参数的 URL: http://.../api/teacher/info/{id}/
    // 注意：根据您的 urls.py 配置，查询特定ID应使用路径参数
    const url = `${API_BASE_URL}${TEACHER_INFO_ENDPOINT}${encodeURIComponent(teacherId)}/`;

    console.log(`Fetching teacher info from: ${url}`);

    let response;
    let data;

    try {
        response = await fetch(url, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                // 认证头（如Token）在此处添加
            },
        });
    } catch (e) {
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }

    // --- 错误处理 ---
    if (!response.ok) {
        try {
            data = await response.json();
        } catch {
            throw new Error(`请求失败，状态码: ${response.status} (${response.statusText})`);
        }

        const errorMessage = data.error || data.message || `请求失败，状态码: ${response.status}`;
        throw new Error(errorMessage);
    }

    // --- 成功处理 ---
    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但数据格式错误（非 JSON）。');
    }

    // 校验：确保返回对象包含工号或姓名
    if (
        typeof data === 'object' &&
        data !== null &&
        (data.employeeId || data.name)
    ) {
        console.log('API successfully validated teacher info data.');
        
        // 返回的数据字段名应与后端 views.py 的格式化输出一致：
        // { name, title, department, employeeId, researchArea, email, phone }
        return data;
    } else {
        console.error('API returned teacher info data in an unexpected format:', data);
        throw new Error('获取到的教师信息数据格式不正确或缺少必要字段。');
    }
}