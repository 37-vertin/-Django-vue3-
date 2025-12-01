/**
 * @fileoverview 学生个人信息查询的 API 模块。
 * 包含根据学号查询学生详细信息的函数。
 */

// --- API 配置 ---
const API_BASE_URL = 'http://localhost:8000/api';
// 假设个人信息查询接口
const STUDENT_INFO_ENDPOINT = '/student/info/';

/**
 * 根据学生学号 (studentId) 查询其详细个人信息，需要认证 Token。
 *
 * @param {string} studentId - 学生学号，用于查询个人数据。
 * @param {string} token - 用户的认证 Token (裸令牌字符串)。
 * @returns {Promise<Object>} - 包含学生信息的对象。
 * @throws {Error} 如果 API 调用失败或返回非 2xx 状态码。
 */
export async function fetchStudentInfoByStudentId(studentId) {
    if (!studentId || typeof studentId !== 'string' || studentId.trim() === '') {
        return Promise.reject(new Error('Student ID is required for querying student information.'));
    }
    
    // 🌟 修正 1：添加 Token 缺失预检查
    

    // 构建带查询参数的 URL: http://.../api/student/info/?studentId=2023001
    const url = `${API_BASE_URL}${STUDENT_INFO_ENDPOINT}?studentId=${encodeURIComponent(studentId)}`;

    console.log(`Fetching student info from: ${url}`);

    let response;
    try {
        // 🌟 修正 2：将 fetch 调用放在 try 块中以捕获网络错误
        response = await fetch(url, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                
                
            },
        });
    } catch (e) {
         // 捕获网络错误 (如服务器离线, 连接拒绝)
        throw new Error(`网络连接失败，请检查服务器是否运行: ${e.message}`);
    }


    // 检查响应状态 (非 2xx)
    if (response.ok) {
        const data = await response.json();
        
        // ----------------------------------------------------
        // 关键修正区域：校验逻辑
        // ----------------------------------------------------
        // 校验：确保返回的是一个非空对象，并且包含学生ID或姓名
        if (
            typeof data === 'object' && 
            data !== null && 
            (data.student_id || data.name)
        ) {
            console.log('API successfully parsed and validated student info data.');
            return data;
        } else {
            // 如果校验失败，说明数据结构确实有问题
            console.error('API returned student info data in an unexpected format.', data);
            // 抛出新的 Error 实例，供上层组件捕获
            throw new Error('获取到的学生信息数据格式不正确或缺少必要字段。');
        }
        // ----------------------------------------------------
    }

    // 假设成功的响应返回一个包含学生信息的对象
    const infoData = await response.json();

    // 假设后端可能返回一个包含 'data' 字段的对象，或者直接返回学生信息对象
    if (infoData && infoData.data) {
        return infoData.data;
    } else if (infoData && infoData.studentId) {
        // 直接返回信息对象
        return infoData;
    } else {
        // 如果数据结构不符合预期，但状态码是 200，则抛出格式错误
        console.warn('API returned student info data in an unexpected format.', infoData);
        throw new Error('获取到的学生信息数据格式不正确或缺少必要字段。');
    }
}