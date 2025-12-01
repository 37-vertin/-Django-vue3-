<template>
    <div class="grades-query-container">
        <h2 class="page-title">🏆 成绩查询</h2>

        <div class="controls">
            <p class="student-info">当前登录学号:
                <span class="student-id-display">{{ currentId || '未获取' }}</span>
            </p>

            <input type="text" v-model="searchTerm" placeholder="按课程名搜索..." class="search-input" />

            <button @click="loadScores" :disabled="isLoading" class="refresh-button">
                <span v-if="isLoading">加载中...</span>
                <span v-else>刷新成绩</span>
            </button>
        </div>

        <p v-if="isLoading" class="loading-message">正在从服务器加载成绩数据...</p>
        <p v-if="errorMessage" class="error-message">错误: {{ errorMessage }}</p>

        <div class="table-wrapper" v-if="!isLoading && !errorMessage">
            <table class="grades-table">
                <thead>
                    <tr>
                        <th @click="sortBy('name')"
                            :class="{ 'sortable': true, 'sorted': sortByField === 'name', [sortDirection === 1 ? 'asc' : 'desc']: sortByField === 'name' }">
                            课程名称 <span class="sort-icon">{{ sortByField === 'name' ? (sortDirection === 1 ? '▲' : '▼') :
                                '' }}</span>
                        </th>
                        <th @click="sortBy('credit')"
                            :class="{ 'sortable': true, 'sorted': sortByField === 'credit', [sortDirection === 1 ? 'asc' : 'desc']: sortByField === 'credit' }">
                            学分 <span class="sort-icon">{{ sortByField === 'credit' ? (sortDirection === 1 ? '▲' : '▼') :
                                '' }}</span>
                        </th>
                        <th @click="sortBy('score')"
                            :class="{ 'sortable': true, 'sorted': sortByField === 'score', [sortDirection === 1 ? 'asc' : 'desc']: sortByField === 'score' }">
                            成绩 <span class="sort-icon">{{ sortByField === 'score' ? (sortDirection === 1 ? '▲' : '▼') :
                                '' }}</span>
                        </th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="score in paginatedScores" :key="score.id">
                        <td class="course-name">{{ score.name }}</td>
                        <td>{{ score.credit }}</td>
                        <td :class="{ 'fail-score': score.score < 60 && typeof score.score === 'number' }">{{
                            score.score }}</td>
                    </tr>
                    <tr v-if="paginatedScores.length === 0 && !isLoading">
                        <td colspan="3" class="no-data-message">
                            {{ searchTerm ? '没有找到匹配的成绩记录。' : '当前学号没有成绩记录。' }}
                        </td>
                    </tr>
                </tbody>
            </table>

            <div class="pagination" v-if="totalPages > 1">
                <button @click="prevPage" :disabled="currentPage === 1" class="page-button">
                    上一页
                </button>
                <span class="page-info">
                    第 {{ currentPage }} 页 / 共 {{ totalPages }} 页
                </span>
                <button @click="nextPage" :disabled="currentPage === totalPages" class="page-button">
                    下一页
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '@/stores/authStore';
// 假设 API 函数已调整为不接收 token 参数
import { fetchStudentCoursesByStudentId } from '@/api/courseApi.js';

const authStore = useAuthStore();
// 仅解构 currentId，移除 authToken
const { currentId } = storeToRefs(authStore);

// --- 响应式数据 ---
const allScores = ref([]);
const searchTerm = ref('');
const sortByField = ref('name');
const sortDirection = ref(1); // 1 for ascending, -1 for descending
const isLoading = ref(false);
const errorMessage = ref('');

// --- 分页数据 ---
const currentPage = ref(1);
const itemsPerPage = 10;

// --- 计算属性 ---

// 过滤和排序后的成绩列表
const filteredScores = computed(() => {
    let filtered = allScores.value;

    // 1. 搜索过滤 (按课程名)
    if (searchTerm.value) {
        const searchLower = searchTerm.value.toLowerCase();
        filtered = filtered.filter(score =>
            score.name && score.name.toLowerCase().includes(searchLower)
        );
    }

    // 2. 排序
    return filtered.sort((a, b) => {
        const aValue = a[sortByField.value];
        const bValue = b[sortByField.value];

        // 优先处理 null/undefined/非数字值，确保它们排在末尾
        const isNumericField = ['credit', 'score', 'gpa'].includes(sortByField.value);

        if (isNumericField) {
            const numA = typeof aValue === 'number' ? aValue : -Infinity * sortDirection.value;
            const numB = typeof bValue === 'number' ? bValue : -Infinity * sortDirection.value;

            if (numA < numB) return -1 * sortDirection.value;
            if (numA > numB) return 1 * sortDirection.value;
            return 0;
        }

        // 字符串比较 (如课程名称)
        if (typeof aValue === 'string') {
            return aValue.localeCompare(bValue) * sortDirection.value;
        }

        if (aValue < bValue) return -1 * sortDirection.value;
        if (aValue > bValue) return 1 * sortDirection.value;
        return 0;
    });
});

// 总平均 GPA 计算
const totalGPA = computed(() => {
    if (allScores.value.length === 0) return 0;

    let totalCreditPoints = 0;
    let totalCredits = 0;

    allScores.value.forEach(score => {
        const credit = score.credit || 0;
        const gpa = score.gpa;

        // 1. 累加所有有效学分（分母）
        if (credit > 0) {
            totalCredits += credit;
        }

        // 2. 累加绩点乘积（分子）：仅在 gpa 是有效数字时
        if (typeof gpa === 'number' && credit > 0) {
            totalCreditPoints += credit * gpa;
        }
    });

    // JavaScript 中 0 / 0 是 NaN，所以必须检查 totalCredits
    return totalCredits > 0 ? totalCreditPoints / totalCredits : 0;
});

// 总页数计算
const totalPages = computed(() => {
    return Math.ceil(filteredScores.value.length / itemsPerPage);
});

// 当前页面的成绩列表
const paginatedScores = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return filteredScores.value.slice(start, end);
});


// --- 方法 ---

const sortBy = (field) => {
    if (sortByField.value === field) {
        sortDirection.value = -sortDirection.value;
    } else {
        sortByField.value = field;
        // 默认分数和绩点降序 (高分在前)，名称升序 (A-Z)
        sortDirection.value = (field === 'name') ? 1 : -1;
    }
    currentPage.value = 1;
};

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

// 加载成绩数据 (核心 API 调用)
const loadScores = async () => {
    if (!currentId.value) {
        errorMessage.value = '请先登录以获取学号。';
        return;
    }

    isLoading.value = true;
    errorMessage.value = '';

    // 重置分页和筛选状态
    currentPage.value = 1;

    try {
        // 🚨 关键修正：API 函数调用时不再传递 Token
        const responseData = await fetchStudentCoursesByStudentId(currentId.value);

        // 后端返回的数据结构应该是：
        // [{ course_code: '...', course_name: '...', credit: X.X, score: Y.Y, gpa: Z.Z }, ...]
        if (Array.isArray(responseData)) {
            allScores.value = responseData.map((item, index) => ({
                // 统一数据格式以兼容排序和显示
                id: item.course_code || `temp-${index}`, // 使用 course_code 作为唯一key
                name: item.course_name,
                credit: parseFloat(item.credit) || 0,
                score: item.score !== null ? parseFloat(item.score) : null, // 保持 null 以便正确处理 'N/A'
                gpa: item.gpa !== null ? parseFloat(item.gpa) : null,
            }));

            if (allScores.value.length === 0 && !errorMessage.value) {
                errorMessage.value = '您当前没有任何成绩记录。';
            }
        } else {
            throw new Error('服务器返回的成绩数据格式不正确。');
        }

    } catch (err) {
        console.error('加载成绩失败:', err);
        // 尝试捕获 HTTP 状态码来给出更准确的错误信息
        const status = err.status;
        if (status === 404) {
            errorMessage.value = `学号 ${currentId.value} 不存在或无成绩记录。`;
        } else {
            errorMessage.value = err.message || '加载成绩数据失败，请检查网络或后端服务。';
        }
        allScores.value = [];
    } finally {
        isLoading.value = false;
    }
};

// --- 观察者 ---
// 🚨 关键修正：只监听 currentId 的变化
watch(currentId, (newId) => {
    if (newId) {
        console.log(`Grades: 检测到学号(${newId})加载完毕。自动加载成绩。`);
        loadScores();
    } else {
        // 退出登录时清除数据
        allScores.value = [];
        errorMessage.value = '';
    }
}, { immediate: true });

// --- 生命周期钩子 ---
onMounted(() => {
    // 逻辑已转移到 watch 中
});
</script>

<style scoped>
/* ... (你的 CSS 样式代码) ... */

.grades-query-container {
    padding: 30px;
    background-color: #ffffff;
    border-radius: 12px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
}

.page-title {
    color: #2c3e50;
    margin-bottom: 25px;
    border-bottom: 3px solid #e74c3c;
    padding-bottom: 10px;
    font-weight: 700;
}

/* --- 统计卡片 --- */
.gpa-summary-card {
    background-color: #fcebeb;
    /* 淡红色背景 */
    color: #c0392b;
    /* 深红色文字 */
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 30px;
    text-align: center;
    border: 1px solid #e74c3c30;
}

.gpa-summary-card h3 {
    margin-top: 0;
    font-size: 1.2em;
}

.gpa-value {
    font-size: 2.8em;
    font-weight: 800;
    line-height: 1;
    margin: 10px 0 0;
}


/* --- 控件区域 --- */
.controls {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    margin-bottom: 25px;
    align-items: center;
    border-bottom: 1px dashed #eee;
    padding-bottom: 20px;
}

.student-info {
    font-size: 14px;
    font-weight: 500;
    color: #7f8c8d;
    flex-shrink: 0;
}

.student-id-display {
    font-weight: bold;
    color: #2c3e50;
    background-color: #ecf0f1;
    padding: 4px 8px;
    border-radius: 4px;
}

/* 移除 .filter-group 样式 */

.term-select,
.search-input {
    padding: 10px 15px;
    border: 1px solid #ccc;
    border-radius: 6px;
    transition: border-color 0.3s;
}

.term-select:focus,
.search-input:focus {
    border-color: #e74c3c;
    outline: none;
}

.search-input {
    flex-grow: 1;
    min-width: 200px;
}

.refresh-button {
    padding: 10px 20px;
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.3s;
    font-weight: 600;
}

.refresh-button:hover:not(:disabled) {
    background-color: #c0392b;
}

.refresh-button:disabled {
    background-color: #f3a699;
    cursor: not-allowed;
}

/* --- 表格样式 --- */
.table-wrapper {
    overflow-x: auto;
}

.grades-table {
    width: 100%;
    border-collapse: collapse;
    min-width: 600px;
    /* 调整最小宽度，因为少了一列 */
}

.grades-table th {
    cursor: pointer;
    background-color: #f8f9fa;
    color: #7f8c8d;
    font-weight: 600;
    text-transform: uppercase;
    font-size: 14px;
    position: relative;
    user-select: none;
}

.grades-table th,
.grades-table td {
    padding: 15px;
    text-align: left;
    border-bottom: 1px solid #ecf0f1;
}

.grades-table tbody tr:hover {
    background-color: #f4f6f7;
}

.course-name {
    font-weight: bold;
    color: #34495e;
}

.fail-score {
    color: #e74c3c;
    font-weight: 700;
    /* 突出不及格 */
}

.gpa-column {
    font-weight: 600;
    color: #27ae60;
    /* 绿色强调 GPA */
}

/* 排序指示器 */
.sortable {
    transition: background-color 0.2s;
}

.sortable:hover {
    background-color: #eff2f4;
}

.sortable.sorted {
    background-color: #f0f4f7;
    color: #2c3e50;
}

.sort-icon {
    margin-left: 5px;
    font-size: 0.8em;
    vertical-align: middle;
}

/* --- 消息样式 --- */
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
}

.error-message {
    background-color: #fbe6e6;
    color: #c0392b;
}

.no-data-message {
    color: #95a5a6;
    padding: 40px;
}

/* --- 分页样式 --- */
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-top: 25px;
    gap: 15px;
}

.page-button {
    padding: 8px 15px;
    background-color: #34495e;
    /* 深蓝/灰色作为分页背景 */
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.page-button:hover:not(:disabled) {
    background-color: #2c3e50;
}

.page-button:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
}

.page-info {
    color: #7f8c8d;
    font-size: 15px;
}
</style>