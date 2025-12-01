// --- API 配置 ---
const API_BASE_URL = 'http://localhost:8000/api';
// 假设课程查询接口
const COURSE_QUERY_ENDPOINT = '/student/courses/';



// 修正：删除函数签名中的 token 参数
export async function fetchStudentCoursesByStudentId(studentId) {
  if (!studentId || typeof studentId !== 'string' || studentId.trim() === '') {
    return Promise.reject(new Error('Student ID is required for querying courses.'));   }

  // 构建带查询参数的 URL: http://.../api/student/courses/?studentId=2023001
  const url = `${API_BASE_URL}${COURSE_QUERY_ENDPOINT}?studentId=${encodeURIComponent(studentId)}`;

  console.log(`Fetching courses from: ${url}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: {
      
      // 修正：删除 Authorization 头部
    },
  });

  // 检查响应状态
     if (!response.ok) {
       let errorDetail = `查询课程失败。状态码: ${response.status}`;
        try {
         const errorData = await response.json();
         errorDetail = errorData.detail || errorData.message || errorDetail;
        } catch (e) {
     // 忽略 JSON 解析错误
        }
        const error = new Error(errorDetail);
            error.status = response.status;
            throw error;
        }

  // 假设成功的响应返回课程数组
  const coursesData = await response.json();
  // 后端可能直接返回数组，也可能返回一个包含数据的对象 (例如 { data: [...], total: 5 })
  // 这里我们假设它直接返回数组或一个包含 courses 键的对象
  if (Array.isArray(coursesData)) {
    return coursesData;
  } else if (coursesData && Array.isArray(coursesData.courses)) {
    return coursesData.courses;
  } else {
    // 如果返回格式不符合预期，返回空数组或抛出错误
    console.warn('API returned courses data in an unexpected format.', coursesData);
    return [];
  }
}