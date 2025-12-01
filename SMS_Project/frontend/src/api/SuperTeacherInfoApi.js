/**
 * @fileoverview 超级教师信息查询的 API 模块。
 * 用于根据超级教师工号获取其个人详细信息。
 */

// 📢 注意：请根据您的实际配置调整 API_BASE_URL
const API_BASE_URL = 'http://localhost:8000/api';
// 对应后端 SuperTeacherInfoAPIView 的 GET 接口
const SUPER_TEACHER_INFO_ENDPOINT = '/super/info/'; 

/**
 * 根据超级教师工号查询其详细信息。
 *
 * @param {string} teacherId - 超级教师工号 (STxxxx)。
 * @returns {Promise<Object>} - 包含教师详细信息的对象。
 * (字段包括: name, title, department, employeeId, researchArea, email, phone)
 * @throws {Error} 如果 API 调用失败。
 */
export async function fetchSuperTeacherInfo(teacherId) {
    if (!teacherId || !teacherId.toUpperCase().startsWith('ST')) {
        throw new Error('权限错误：必须提供有效的超级教师 ID (STxxxx)。');
    }
    
    // 构建 URL：/api/super/info/?teacherId=STxxx
    const url = `${API_BASE_URL}${SUPER_TEACHER_INFO_ENDPOINT}?teacherId=${encodeURIComponent(teacherId)}`;

    console.log(`Fetching Super Teacher info for ID: ${teacherId}`);

    let response;
    let data;

    try {
        response = await fetch(url, {
            method: 'GET',
            headers: {
               
                // 📢 实际项目中应在此处添加 Token 用于鉴权
            },
        });
    } catch (e) {
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }

    if (!response.ok) {
        try {
            data = await response.json();
            // 抛出后端返回的错误信息
            throw new Error(data.message || `请求超级教师信息失败，状态码: ${response.status}`);
        } catch {
            throw new Error(`请求超级教师信息失败，状态码: ${response.status} (${response.statusText})`);
        }
    }

    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但数据格式错误（非 JSON）。');
    }
    
    // 返回包含教师信息的对象
    // 预期字段: name, title, department, employeeId, researchArea, email, phone
    return data; 
}