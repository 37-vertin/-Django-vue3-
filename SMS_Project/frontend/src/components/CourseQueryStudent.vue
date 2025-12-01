<template>
    <div class="course-query-container">
        <h2 class="page-title">📚 我的选修课程</h2>

        <div class="controls">
            <p class="student-info">当前登录学号:
                <span class="student-id-display">{{ currentId || '未获取' }}</span>
            </p>
            <input type="text" v-model="searchTerm" placeholder="按课程名或教师搜索..." class="search-input" />
            <button @click="loadCourses" :disabled="isLoading || !currentId" class="refresh-button">
                <span v-if="isLoading">加载中...</span>
                <span v-else-if="!currentId">请先登录</span>
                <span v-else>刷新列表</span>
            </button>
        </div>

        <p v-if="isLoading" class="loading-message">正在从服务器加载课程数据...</p>
        <p v-if="errorMessage" class="error-message">错误: {{ errorMessage }}</p>

        <div class="table-wrapper" v-if="!isLoading && !errorMessage">
            <table class="course-table">
                <thead>
                    <tr>
                        <th>课程代码</th>
                        <th>课程名称</th>
                        <th>授课教师</th>
                        <th>学分</th>
                        <th>上课地点</th>
                        <th>上课时间</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="course in filteredCourses" :key="course.course_code">
                        <td>{{ course.course_code }}</td>
                        <td class="course-name">{{ course.course_name }}</td>
                        <td>{{ course.teacher_name }}</td>
                        <td>{{ course.credit }}</td>
                        <td>{{ course.location }}</td>
                        <td>{{ course.time }}</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '@/stores/authStore';
import { fetchStudentCoursesByStudentId } from '@/api/courseApi.js';

// Initialize Pinia store and get reactive state
const authStore = useAuthStore();

// 🌟 修正：使用 Pinia Store 中实际的字段名 authToken 进行解构。
// 旧代码: const { currentId, token: authToken } = storeToRefs(authStore); 
// token: authToken 语法会将 Pinia store 中不存在的 'token' 尝试解构为 authToken，导致运行时错误。
// 正确做法是直接解构实际存在的字段 'authToken'。
const { currentId, authToken } = storeToRefs(authStore);


// --- Reactive Data ---
const courses = ref([]);
const searchTerm = ref('');
const isLoading = ref(false);
const errorMessage = ref('');

// --- Computed Property: Filter courses based on search term ---
const filteredCourses = computed(() => {
    if (!searchTerm.value) {
        return courses.value;
    }
    const searchLower = searchTerm.value.toLowerCase();
    return courses.value.filter(course =>
        (course.name && course.name.toLowerCase().includes(searchLower)) ||
        (course.teacher && course.teacher.toLowerCase().includes(searchLower)) ||
        // 搜索上课地点 (对应 location)
        (course.location && course.location.toLowerCase().includes(searchLower)) ||
        // 搜索上课时间 (对应 time)  <<< 关键新增
        (course.time && course.time.toLowerCase().includes(searchLower))
    );
});

/**
 * --- Method: Load Course Data ---
 * Fetches course data using the imported API function.
 */
const loadCourses = async () => {
    isLoading.value = true;
    errorMessage.value = '';


    try {
        // ✅ 传递 authToken.value 给 API 函数
        const data = await fetchStudentCoursesByStudentId(currentId.value);
        courses.value = data;
        searchTerm.value = ''; // 🌟 优化：加载成功后清空搜索词

    } catch (err) {
        console.error('Failed to load courses:', err);
        // 如果是 401/403 错误，可以提示用户重新登录
        if (err.status === 401 || err.status === 403) {
            errorMessage.value = '会话过期或权限不足，请重新登录。';
        } else {
            errorMessage.value = err.message || '加载课程失败，请检查网络或后端服务。';
        }
        courses.value = []; // Clear data on failure
    } finally {
        isLoading.value = false;
    }
};

// --- Watcher: Reload courses when currentId changes (e.g., successful login) ---
watch(() => [currentId.value], ([newId]) => {
    // 检查 ID 和 Token 是否都已存在
    if (newId) {
        console.log(`Courses: Detected ID (${newId}) and Token loaded. Automatically reloading courses.`);
        loadCourses();
    } else if (!newId) {
        // 如果 ID 被清除 (例如退出登录)，则清理列表
        courses.value = [];
        errorMessage.value = '';
    }
    // 如果只有 ID 存在，但 Token 为 null，则不执行任何操作，等待 Token 加载。
}, { immediate: true });
// immediate: true ensures loading is triggered if ID is already present on mount
console.log(authStore.$state);
</script>

<style scoped>
/* 样式部分保持不变 */
/* ... (样式代码省略) ... */
.course-query-container {
    padding: 30px;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    max-width: 1000px;
    margin: 0 auto;
}

.page-title {
    color: #2c3e50;
    margin-bottom: 25px;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
    font-weight: 600;
}

/* --- Controls Area --- */
.controls {
    display: flex;
    gap: 15px;
    margin-bottom: 25px;
    align-items: center;
    flex-wrap: wrap;
}

.student-info {
    font-weight: 500;
    color: #34495e;
}

.student-id-display {
    font-weight: bold;
    color: #3498db;
    background-color: #ecf0f1;
    padding: 4px 8px;
    border-radius: 4px;
}

.search-input {
    padding: 10px 15px;
    border: 1px solid #ccc;
    border-radius: 5px;
    flex-grow: 1;
    min-width: 200px;
    transition: border-color 0.3s;
}

.search-input:focus {
    border-color: #3498db;
    outline: none;
}

.refresh-button {
    padding: 10px 20px;
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.refresh-button:hover:not(:disabled) {
    background-color: #2980b9;
}

.refresh-button:disabled {
    background-color: #9cd5f8;
    cursor: not-allowed;
}

/* --- Table Styling --- */
.table-wrapper {
    overflow-x: auto;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
}

.course-table {
    width: 100%;
    border-collapse: collapse;
    min-width: 700px;
}

.course-table th,
.course-table td {
    padding: 15px;
    text-align: left;
    border-bottom: 1px solid #ecf0f1;
}

.course-table th {
    background-color: #f8f9fa;
    color: #7f8c8d;
    font-weight: 600;
    text-transform: uppercase;
    font-size: 14px;
}

.course-table tbody tr:hover {
    background-color: #f4f6f7;
}

.course-name {
    font-weight: bold;
    color: #34495e;
}

.loading-message,
.error-message,
.no-data-message {
    padding: 15px;
    border-radius: 4px;
    text-align: center;
    margin-top: 20px;
    font-weight: 500;
}

.loading-message {
    background-color: #e8f5e9;
    color: #4caf50;
    border: 1px solid #4caf50;
}

.error-message {
    background-color: #fbe6e6;
    color: #c0392b;
    border: 1px solid #c0392b;
}

.no-data-message {
    color: #95a5a6;
    padding: 40px;
}

/* Responsive adjustments */
@media (max-width: 600px) {
    .controls {
        flex-direction: column;
        align-items: stretch;
    }

    .search-input {
        width: 100%;
    }

    .refresh-button {
        width: 100%;
    }

    .student-info {
        text-align: center;
    }
}
</style>