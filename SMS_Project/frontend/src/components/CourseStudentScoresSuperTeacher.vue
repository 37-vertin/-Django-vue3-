<template>
    <div class="student-scores-container">
        <h2 class="page-title">📝 课程学生成绩总览</h2>

        <div class="controls">
            <div class="control-group">
                <label for="course-select">选择课程:</label>
                <select id="course-select" v-model="selectedCourseId" @change="fetchStudentScores" class="course-select"
                    :disabled="isLoadingCoursesList">
                    <option disabled value="">请选择一门课程</option>
                    <option v-for="course in coursesList" :key="course.id" :value="course.id">
                        [{{ course.code }}] {{ course.name }} - ({{ course.teacher }})
                    </option>
                </select>
            </div>

            <input type="text" v-model="searchTerm" placeholder="搜索学生姓名或学号..." class="search-input"
                :disabled="!selectedCourseId" />

            <button @click="fetchStudentScores" :disabled="isLoadingScores || !selectedCourseId" class="refresh-button">
                <span v-if="isLoadingScores">加载中...</span>
                <span v-else>刷新列表</span>
            </button>
        </div>

        <p v-if="errorMessage" class="error-message">错误: {{ errorMessage }}</p>

        <div class="table-wrapper" v-if="selectedCourseId && !isLoadingScores && !errorMessage">
            <h3 class="current-course-title">当前课程：{{ currentCourseName }}</h3>

            <table class="scores-table">
                <thead>
                    <tr>
                        <th @click="sortBy('studentId')" class="sortable">学号</th>
                        <th @click="sortBy('studentName')" class="sortable">学生姓名</th>
                        <th>所属班级</th>
                        <th @click="sortBy('score')" class="sortable">成绩</th>
                        <th @click="sortBy('gpa')" class="sortable">绩点 (GPA)</th>

                    </tr>
                </thead>
                <tbody>
                    <tr v-for="score in paginatedScores" :key="score.studentId">
                        <td>{{ score.studentId }}</td>
                        <td class="student-name">{{ score.studentName }}</td>
                        <td>{{ score.className }}</td>
                        <td :class="{ 'fail-score': score.score < 60 }">{{ score.score }}</td>
                        <td>{{ score.gpa ? score.gpa.toFixed(2) : 'N/A' }}</td>

                    </tr>
                    <tr v-if="paginatedScores.length === 0">
                        <td colspan="6" class="no-data-message">
                            {{ searchTerm ? '没有找到匹配的学生。' : '该课程暂无学生成绩数据。' }}
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <p v-else-if="!selectedCourseId && !isLoadingScores && !isLoadingCoursesList" class="no-selection-message">
            请先从上方下拉列表中选择一门课程进行查询。
        </p>

        <div class="pagination-controls" v-if="filteredScores.length > itemsPerPage">
            <button @click="prevPage" :disabled="currentPage === 1">上一页</button>
            <span> 第 {{ currentPage }} 页 / 共 {{ totalPages }} 页 </span>
            <button @click="nextPage" :disabled="currentPage === totalPages">下一页</button>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

// 🌟 关键修正 1: 导入超级教师专用的 API 函数
import { fetchAllCoursesForSuperTeacher } from '@/api/SuperTeacherApi.js';
import { fetchStudentScoresByCourse } from '@/api/StudentScoresApi.js';

// --- 辅助函数：模拟获取当前登录 ID ---
/**
 * 📢 TODO: 实际项目中，请替换为从 Pinia/Vuex Store 或 localStorage 获取的真实 ID。
 * 确保它返回的是当前登录用户的 ID (如 'ST001')。
 */
const getCurrentUserId = () => {
    // ⚠️ 假设当前登录的是超级教师 ST001
    return 'ST001';
};

// --- 响应式数据 (保持不变) ---
const coursesList = ref([]);
const selectedCourseId = ref('');
const studentScores = ref([]);
const searchTerm = ref('');
const isLoadingCoursesList = ref(false);
const isLoadingScores = ref(false);
const errorMessage = ref('');
const sortByField = ref('studentId');
const sortDirection = ref(1);

// --- 分页数据 (保持不变) ---
const currentPage = ref(1);
const itemsPerPage = 20;

// --- 辅助函数：计算 GPA (保持不变) ---
const calculateGpa = (score) => {
    if (score === null || score === undefined) return null;
    try {
        const scoreVal = parseFloat(score);
        if (isNaN(scoreVal)) return null;

        if (scoreVal >= 90) return 4.0;
        if (scoreVal >= 80) return 3.0;
        if (scoreVal >= 70) return 2.0;
        if (scoreVal >= 60) return 1.0;
        return 0.0;
    } catch {
        return null;
    }
};

// --- 计算属性 (保持不变) ---
const currentCourseName = computed(() => {
    const course = coursesList.value.find(c => c.id === selectedCourseId.value);
    if (!course) return '未选择课程';
    return `[${course.code || 'N/A'}] ${course.name || 'N/A'} (${course.term || 'N/A'} - ${course.teacher || 'N/A'})`;
});

const filteredScores = computed(() => {
    let scoresWithGpa = studentScores.value.map(scoreItem => ({
        ...scoreItem,
        gpa: scoreItem.gpa !== undefined && scoreItem.gpa !== null ? scoreItem.gpa : calculateGpa(scoreItem.score)
    }));

    let filtered = scoresWithGpa;

    if (searchTerm.value) {
        const searchLower = searchTerm.value.toLowerCase();
        filtered = filtered.filter(score =>
            (score.studentName && score.studentName.toLowerCase().includes(searchLower)) ||
            (score.studentId && score.studentId.includes(searchLower))
        );
    }

    return filtered.sort((a, b) => {
        const aValue = a[sortByField.value] === null || a[sortByField.value] === undefined ? (sortByField.value === 'score' || sortByField.value === 'gpa' ? -Infinity * sortDirection.value : '') : a[sortByField.value];
        const bValue = b[sortByField.value] === null || b[sortByField.value] === undefined ? (sortByField.value === 'score' || sortByField.value === 'gpa' ? -Infinity * sortDirection.value : '') : b[sortByField.value];

        if (aValue < bValue) return -1 * sortDirection.value;
        if (aValue > bValue) return 1 * sortDirection.value;
        return 0;
    });
});

const totalPages = computed(() => {
    return Math.ceil(filteredScores.value.length / itemsPerPage);
});

const paginatedScores = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return filteredScores.value.slice(start, end);
});


// --- 方法 ---

// 1. 获取所有可查询的课程列表 (初次加载)
const fetchCoursesList = async () => {
    isLoadingCoursesList.value = true;
    errorMessage.value = '';

    const currentTeacherId = getCurrentUserId();

    // 检查 ID 是否为超级教师（额外的客户端安全检查）
    if (!currentTeacherId.startsWith('ST')) {
        errorMessage.value = `权限错误：该组件仅供超级教师使用 (ID: ${currentTeacherId})。`;
        isLoadingCoursesList.value = false;
        return;
    }

    try {
        // 🌟 修正 API 调用：使用 fetchAllCoursesForSuperTeacher
        const responseData = await fetchAllCoursesForSuperTeacher(currentTeacherId);

        // 假设 fetchAllCoursesForSuperTeacher 返回一个课程数组
        coursesList.value = responseData;

        if (coursesList.value.length > 0) {
            selectedCourseId.value = coursesList.value[0].id;
            // 链式调用：获取列表后立即加载第一个课程的成绩
            await fetchStudentScores();
        } else {
            errorMessage.value = '系统暂无课程记录或加载失败。';
        }

    } catch (err) {
        console.error('Failed to load course list:', err);
        errorMessage.value = err.message || '加载课程列表失败，请检查网络和 API 实现。';
        coursesList.value = [];
    } finally {
        isLoadingCoursesList.value = false;
    }
};

// 2. 根据选中的课程ID加载学生成绩 (保持不变)
const fetchStudentScores = async () => {
    if (!selectedCourseId.value) return;

    isLoadingScores.value = true;
    errorMessage.value = '';
    currentPage.value = 1;

    try {
        // 调用通用学生成绩 API
        const responseData = await fetchStudentScoresByCourse(selectedCourseId.value);
        studentScores.value = responseData;
    } catch (err) {
        console.error('Failed to load student scores:', err);
        errorMessage.value = err.message || '加载学生成绩列表失败，请检查网络。';
        studentScores.value = [];
    } finally {
        isLoadingScores.value = false;
    }
};

// 3. 排序函数 (保持不变)
const sortBy = (field) => {
    if (sortByField.value === field) {
        sortDirection.value = -sortDirection.value;
    } else {
        sortByField.value = field;
        sortDirection.value = 1;
    }
    currentPage.value = 1;
};

// 4. 分页函数 (保持不变)
const nextPage = () => {
    if (currentPage.value < totalPages.value) {
        currentPage.value++;
    }
};

const prevPage = () => {
    if (currentPage.value > 1) {
        currentPage.value--;
    }
};

// --- 生命周期钩子 ---
onMounted(() => {
    fetchCoursesList(); // 页面加载时先获取课程列表
});
</script>

<style scoped>
/* 样式部分保持不变 */
.student-scores-container {
    padding: 30px;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.page-title {
    color: #34495e;
    margin-bottom: 25px;
    border-bottom: 2px solid #e74c3c;
    padding-bottom: 10px;
    font-weight: 600;
}

/* --- 控制区域 --- */
.controls {
    display: flex;
    gap: 20px;
    margin-bottom: 30px;
    align-items: flex-end;
    /* 使内容对齐底部 */
    flex-wrap: wrap;
}

.control-group {
    display: flex;
    flex-direction: column;
}

.control-group label {
    font-size: 14px;
    color: #555;
    margin-bottom: 5px;
}

.course-select,
.search-input {
    padding: 10px 15px;
    border: 1px solid #ccc;
    border-radius: 5px;
    transition: border-color 0.3s;
    min-width: 250px;
}

.search-input {
    align-self: flex-end;
    /* 对齐到 control-group 底部 */
}

.course-select:focus,
.search-input:focus {
    border-color: #e74c3c;
    outline: none;
}

.refresh-button {
    padding: 10px 20px;
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.refresh-button:hover:not(:disabled) {
    background-color: #c0392b;
}

.refresh-button:disabled {
    background-color: #f0c3bd;
    cursor: not-allowed;
}

/* --- 表格样式 --- */
.current-course-title {
    font-size: 18px;
    color: #2980b9;
    margin-bottom: 15px;
    font-weight: 500;
}

.table-wrapper {
    overflow-x: auto;
}

.scores-table {
    width: 100%;
    border-collapse: collapse;
    min-width: 700px;
}

.scores-table th,
.scores-table td {
    padding: 12px 15px;
    text-align: left;
    border-bottom: 1px solid #ecf0f1;
}

.scores-table th {
    background-color: #f8f9fa;
    color: #7f8c8d;
    font-weight: 600;
    font-size: 14px;
}

.sortable {
    cursor: pointer;
}

.scores-table tbody tr:hover {
    background-color: #f4f6f7;
}

.student-name {
    font-weight: 500;
    color: #34495e;
}

.fail-score {
    color: #e74c3c;
    font-weight: bold;
}

.edit-btn {
    padding: 6px 10px;
    background-color: #2ecc71;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
}

/* --- 提示信息 --- */
.loading-message,
.error-message,
.no-data-message,
.no-selection-message {
    padding: 15px;
    border-radius: 4px;
    text-align: center;
    margin-top: 20px;
    font-weight: 500;
}

.error-message {
    background-color: #fbe6e6;
    color: #c0392b;
}

.no-selection-message {
    background-color: #f0f7ff;
    color: #2980b9;
    border: 1px solid #c9e2f8;
    padding: 40px;
    font-size: 18px;
}

/* --- 分页 --- */
.pagination-controls {
    text-align: center;
    margin-top: 25px;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 15px;
}

.pagination-controls button {
    padding: 8px 15px;
    background-color: #95a5a6;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
}

.pagination-controls button:disabled {
    background-color: #ecf0f1;
    cursor: not-allowed;
}
</style>