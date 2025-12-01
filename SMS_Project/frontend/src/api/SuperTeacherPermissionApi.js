// 文件名: src/api/SuperTeacherPermissionApi.js 
const API_BASE_URL = 'http://localhost:8000/api';

/**
 * 封装基础 Fetch 请求
 * 🚨 核心修正：维持 credentials: 'include'
 */
const apiFetch = async (url, options = {}) => {
    // 默认 options
    const defaultOptions = {
        // 跨域请求携带 Cookie/Session
        credentials: 'include',
        headers: {
            
        }
    };

    // 合并传入的 options 和 defaultOptions
    const mergedOptions = {
        ...defaultOptions,
        ...options,
        headers: {
            // 默认添加 Content-Type，如果传入的 options 中有，则覆盖
            'Content-Type': 'application/json',
            ...(options.headers || {})
        }
    };

    try {
        const response = await fetch(API_BASE_URL + url, mergedOptions);
        
        if (!response.ok) {
            let errorData;
            try { 
                errorData = await response.json(); 
            } catch { 
                errorData = { message: `服务器返回 ${response.status} 错误。` }; 
            }
            const error = new Error(errorData.message || `请求失败，状态码: ${response.status}`);
            error.status = response.status;
            throw error;
        }
        
        const data = await response.json();
        return data;
    } catch (error) {
        console.error("API Fetch Error:", error);
        throw error;
    }
};

// =======================================================
// 超级教师权限管理 API (基于 GradeOverridePermission 模型)
// =======================================================

/**
 * 1. 获取所有教师列表 (用于授权页面)
 * 假设后端路由: /super-teacher/all-teachers/
 * 🚨 关键修正 1：接收 teacherId 并作为查询参数传递。
 */
export const fetchAllTeachers = async (teacherId) => {
    if (!teacherId || !teacherId.toUpperCase().startsWith('ST')) {
        throw new Error('缺少有效的超级教师ID，无法获取所有教师列表。');
    }
    
    // 构造包含 teacherId 的 URL：/super-teacher/all-teachers/?teacherId=STxxx
    const url = `/super-teacher/all-teachers/?teacherId=${encodeURIComponent(teacherId)}`; 
    
    return await apiFetch(url, { method: 'GET' });
};

/**
 * 2. 获取指定课程的当前授权信息 (用于授权页面)
 * 对应查询 CourseGradeLock 和 GradeOverridePermission 表
 * 假设后端路由: /super-teacher/course-override-status/
 * 🚨 关键修正 2：接收 superTeacherId 并作为查询参数传递。
 */
export const fetchCourseOverrideStatus = async (courseId, superTeacherId) => {
    if (!courseId) return { isLocked: false, overrideTeacherId: null, overrideTeacherName: null };
    
    if (!superTeacherId || !superTeacherId.toUpperCase().startsWith('ST')) {
        throw new Error('缺少有效的超级教师ID，无法查询课程权限状态。');
    }

    // 构造 URL：/super-teacher/course-override-status/?courseId=Cxxx&teacherId=STxxx
    const url = `/super-teacher/course-override-status/?courseId=${courseId}&teacherId=${superTeacherId}`;
    
    // 假设后端返回 { isLocked: true/false, overrideTeacherId: 'T001', overrideTeacherName: '王老师' }
    return await apiFetch(url, { method: 'GET' });
};

/**
 * 3. 🎯 独立检查普通教师是否拥有特定课程的特殊修改权限
 * 假设后端路由: /super-teacher/check-permission/
 * 📢 注意：此 API 检查的是普通教师权限，但如果该接口本身也受 IsSuperTeacherNoAuth 保护，
 * 还需要将 superTeacherId 加入 URL (此处保留原样，因为它本身就有 teacherId)
 */
export const checkOverridePermission = async (teacherId, courseId) => {
    if (!teacherId || !courseId) return false;

    // 此处的 teacherId 是普通教师 ID，与权限类检查的 superTeacherId 含义不同，
    // 如果此接口不需要超级教师权限，则无需修正。
    const url = `/super-teacher/check-permission/?teacherId=${teacherId}&courseId=${courseId}`;
    
    // 假设后端返回 { has_permission: true/false }
    const response = await apiFetch(url, { method: 'GET' });
    
    return response.has_permission === true; 
};


/**
 * 4. 超级教师授权普通教师修改锁定成绩
 * 假设后端路由: /super-teacher/grant-override/
 * 🚨 关键修正 3：将 superTeacherId 加入 URL 查询参数，以便 IsSuperTeacherNoAuth 检查。
 */
export const grantOverridePermissionApi = async (superTeacherId, courseId, targetTeacherId) => {
    if (!superTeacherId || !courseId || !targetTeacherId) {
        throw new Error("授权所需参数不完整。");
    }

    // 构造 URL：/super-teacher/grant-override/?teacherId=STxxx
    const url = `/super-teacher/grant-override/?teacherId=${encodeURIComponent(superTeacherId)}`;

    // 将操作所需的参数放入 Body
    const body = JSON.stringify({ superTeacherId, courseId, targetTeacherId });

    const responseData = await apiFetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: body
    });

    return responseData;
};

/**
 * 5. 超级教师取消授权
 * 假设后端路由: /super-teacher/revoke-override/
 * 🚨 关键修正 4：将 superTeacherId 加入 URL 查询参数，以便 IsSuperTeacherNoAuth 检查。
 */
export const revokeOverridePermissionApi = async (superTeacherId, courseId) => {
    if (!superTeacherId || !courseId) {
        throw new Error("取消授权所需参数不完整。");
    }

    // 构造 URL：/super-teacher/revoke-override/?teacherId=STxxx
    const url = `/super-teacher/revoke-override/?teacherId=${encodeURIComponent(superTeacherId)}`;

    const body = JSON.stringify({ superTeacherId, courseId });

    const responseData = await apiFetch(url, {
        method: 'POST', 
        body: body
    });

    return responseData;
};