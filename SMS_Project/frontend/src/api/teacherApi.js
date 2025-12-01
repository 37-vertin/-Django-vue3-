// src/api/teacherApi.js 或 src/api/scoreApi.js
const API_BASE_URL = 'http://localhost:8000/api';

/**
 * 封装基础 Fetch 请求
 * @param {string} url - 请求的完整路径
 * @param {object} options - Fetch API options
 * @returns {Promise<any>} - 返回解析后的 JSON 数据
 */
const apiFetch = async (url, options = {}) => {
    try {
        const defaultOptions = {
            // 【关键修正】：确保请求携带 Cookie (包括 sessionid)
            credentials: 'include', 
        };
        const finalOptions = { ...defaultOptions, ...options };
        
        const response = await fetch(API_BASE_URL + url, finalOptions);

        // 如果 HTTP 状态码表示失败 (4xx 或 5xx)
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

        // 尝试解析 JSON
        const data = await response.json();
        return data;

    } catch (error) {
        console.error("API Fetch Error:", error);
        // 重新抛出错误，供上层组件捕获
        throw error;
    }
};

/**
 * 1. 获取教师的课程列表
 * 对应后端视图: TeacherCourseListAPIView
 * @param {string} teacherId - 教师的 ID
 * @returns {Promise<Array<Object>>} - 课程列表
 */
export const fetchTeacherCourses = async (teacherId) => {
    if (!teacherId) {
        throw new Error("必须提供教师 ID。");
    }

    const url = `/teacher/my-courses/?teacherId=${teacherId}`; 
    const responseData = await apiFetch(url, { method: 'GET' });
    

    if (responseData && Array.isArray(responseData.courses)) {
        console.log(`Successfully fetched ${responseData.courses.length} courses.`);
        return responseData.courses;
    } else {
        throw new Error("获取到的课程数据格式不正确或为空。");
    }
};

/**
 * 2. 获取某一课程的学生名单及成绩
 * 对应后端视图: TeacherCourseStudentsAPIView
 * * ⚠️ 关键修改：返回结构改为 { isLocked: bool, students: [...] }
 * * @param {number|string} courseId - 课程 ID
 * @returns {Promise<{isLocked: boolean, students: Array<Object>}>} - 学生名单、成绩及锁定状态
 */
export const fetchStudentScoresByCourseId = async (courseId) => {
    if (!courseId) {
        throw new Error("必须提供课程 ID。");
    }

   const url = `/teacher/course-students/?courseId=${courseId}`;
    
    // 假设后端返回 { message: ..., students: [...] }
   const responseData = await apiFetch(url, { method: 'GET' });

    if (responseData && Array.isArray(responseData.students)) {
        console.log(`Successfully fetched ${responseData.students.length} students for course ${courseId}.`);
        
        // --- 修正逻辑：兼容 Vue 组件所需的锁定状态 (isLocked) ---
        // ⚠️ 模拟/默认锁定状态：这里默认设置为 false。
        // 实际部署时，后端需要修改 TeacherCourseStudentsAPIView 
        // 来查询并返回该课程的真实锁定状态。
        const isLockedStatus = responseData.isLocked || false; 

        return {
            isLocked: isLockedStatus,
            students: responseData.students
        };
        // --------------------------------------------------------
    } else {
        throw new Error("获取到的学生成绩名单数据格式不正确或为空。");
    }
};


// ⚠️ 3. updateStudentScore 函数已移除，因为前端不再支持单个保存。


/**
 * 4. 提交并锁定某一课程的所有成绩 (原 lockGradesApi，现负责批量提交到 /update/ 路由)
 * 对应后端视图: TeacherScoreUpdateAPIView (批量处理版)
 * @param {string} teacherId - 教师 ID (现在用于后端权限检查)
 * @param {number|string} courseId - 课程 ID
 * @param {Array<Object>} allScores - 包含 {studentId, score} 的数组
 * @returns {Promise<Object>} - 后端返回的消息对象及锁定状态
 */
export const lockGradesApi = async (teacherId, courseId, allScores) => {
    if (!courseId || !allScores || allScores.length === 0 || !teacherId) {
        throw new Error("锁定成绩所需参数不完整或分数列表为空。");
    }

    // 路由保持不变，但现在发送批量数据
    const url = `/teacher/score/update/`; 
    
    // 📢 关键修正：确保将 teacherId 添加到请求体中，供后端权限类使用
    const body = JSON.stringify({
        teacherId: teacherId,   // <-- 【新增/修正点】
        courseId: courseId,
        scores: allScores 
    });

    // 实际的 POST 请求
    const responseData = await apiFetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: body
    });
    
    console.log(`Batch update and lock successful for Course ${courseId}.`);
    return responseData;
};

/**
 * 3. 🎯 核心新增：更新单个学生的课程成绩 (用于特殊修改，必须记录原因和操作人)
 * 对应后端视图: TeacherScoreOverrideAPIView (需处理 GradeOverrideLog)
 * @param {string} studentId - 学生 ID
 * @param {number|string} courseId - 课程 ID
 * @param {number} newScore - 新的成绩 (0-100)
 * @param {string} teacherId - 当前操作教师 ID (对应 GradeOverrideLog.TEACHER_ID)
 * @param {string} reason - 修改原因 (必填，对应 GradeOverrideLog.REASON)
 * @returns {Promise<Object>} - 后端返回的消息对象
 */
export const updateStudentScore = async (studentId, courseId, newScore, teacherId, reason) => {
    if (!studentId || !courseId || typeof newScore !== 'number' || !teacherId || !reason || reason.length < 50) {
        throw new Error("更新成绩所需参数不完整或原因不足 50 字。");
    }

    // 假设后端有一个单独的路由处理带原因的特殊修改
    const url = `/teacher/score/override/update/`; 

    const body = JSON.stringify({
        studentId: studentId,
        courseId: courseId,
        newScore: newScore,
        teacherId: teacherId, 
        reason: reason 
    });

    const responseData = await apiFetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: body
    });

    return responseData;
};