// API 配置
const API_BASE_URL = 'http://localhost:8000/api';
const LOGIN_ENDPOINT = '/login/';

/**
 * 教师登录认证函数。
 * * @param {string} teacherId 教师工号
 * @param {string} password 密码
 * @returns {Promise<object>} 如果认证成功 (roleCode 0 或 2)，返回包含身份代码和数据的对象。
 * @throws {Error} 如果认证失败（HTTP 错误或 roleCode 1）。
 */
export async function loginTeacher(teacherId, password) {
    // 完整的登录 URL
    const url = `${API_BASE_URL}${LOGIN_ENDPOINT}`; 

    const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include', // 🚨 关键修复：允许跨域请求携带和保存 Cookie
        body: JSON.stringify({ teacherId, password })
    });

    // 1. 统一处理非 2xx 响应 (例如 401, 500)
    if (!response.ok) {
        let errorDetail = '登录失败，请检查网络或联系管理员。';
        try {
            // 尝试解析后端返回的详细错误信息
            const errorData = await response.json();
            errorDetail = errorData.detail || errorData.message || errorDetail;
        } catch (e) {
            // 如果 JSON 解析失败，维持默认错误信息
        }
        const error = new Error(errorDetail);
        error.status = response.status;
        throw error;
    }

    // 2. 假设响应是 2xx 成功状态，解析响应体获取身份代码
    const data = await response.json();
    
    // 假设后端返回的 JSON 中有一个字段 'roleCode' 包含 0, 1, 2
    const roleCode = data.roleCode; 

    if (roleCode === undefined || roleCode === null) {
        throw new Error('登录成功，但服务器未返回预期的身份代码。');
    }

    // 3. 根据 roleCode 进行业务逻辑判断
    if (roleCode === 99) {
        // roleCode 1: 没有该数据 (假设这代表用户不存在或密码错误)
        const error = new Error('工号或密码错误，请重新输入。');
        error.roleCode = 99;
        throw error;
    } 
    
    // roleCode 0: 正常老师 (Normal Teacher)
    // roleCode 2: 超级老师 (Super Teacher / Admin)
    
    // 对于 0 或 2 的情况，认为登录成功
    return data;
}