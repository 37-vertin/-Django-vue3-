/**
 * @fileoverview 超级教师课程列表查询的 API 模块。
 * 用于获取超级教师（SuperTeacher）可查看的所有课程列表。
 */

// 📢 注意：请根据您的实际配置调整 API_BASE_URL
const API_BASE_URL = 'http://localhost:8000/api'; 
// 假设这是超级教师获取系统所有课程的接口，对应后端 /api/super/all-courses/
const SUPER_ALL_COURSES_ENDPOINT = '/super/all-courses/'; 

/**
 * 获取系统中所有课程列表（专为超级教师设计）。
 * * @param {string} teacherId - 超级教师工号 (用于身份验证，通常是 STxxxx)。
 * @returns {Promise<Array>} - 包含所有课程对象的数组。
 * @throws {Error} 如果 API 调用失败。
 */
export async function fetchAllCoursesForSuperTeacher(teacherId) {
    if (!teacherId || !teacherId.toUpperCase().startsWith('ST')) {
        throw new Error('权限错误：必须提供有效的超级教师 ID (STxxxx)。');
    }
    
    // 构建 URL：/api/super/all-courses/?teacherId=STxxx
    const url = `${API_BASE_URL}${SUPER_ALL_COURSES_ENDPOINT}?teacherId=${encodeURIComponent(teacherId)}`;

    console.log(`Fetching ALL courses list for Super Teacher: ${teacherId}`);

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
            throw new Error(data.message || `请求课程列表失败，状态码: ${response.status}`);
        } catch {
            throw new Error(`请求课程列表失败，状态码: ${response.status} (${response.statusText})`);
        }
    }

    try {
        data = await response.json();
    } catch {
        throw new Error('服务器返回成功状态，但数据格式错误（非 JSON）。');
    }
    
    // 假设后端返回格式为 { message: '...', courses: [...] }
    if (!data.courses || !Array.isArray(data.courses)) {
         throw new Error('API 返回数据格式错误：缺少 "courses" 数组。');
    }

    return data.courses; // 返回课程数组
}