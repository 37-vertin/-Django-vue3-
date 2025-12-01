<template>
    <div class="teacher-course-query-container">
        <h2 class="page-title">🧑‍🏫 教师授课课程查询</h2>

        <div class="controls">

            <input type="text" v-model="searchTerm" placeholder="搜索教师姓名/工号或课程名称..." class="search-input" />

            <button @click="loadCourses" :disabled="isLoading" class="refresh-button">
                <span v-if="isLoading">加载中...</span>
                <span v-else>刷新课程列表</span>
            </button>
        </div>

        <p v-if="isLoading" class="loading-message">正在加载教师授课课程数据...</p>
        <p v-if="errorMessage" class="error-message">错误: {{ errorMessage }}</p>

        <div class="table-wrapper" v-if="!isLoading && !errorMessage">
            <table class="course-table">
                <thead>
                    <tr>
                        <th>教师ID</th>
                        <th class="teacher-name">教师姓名</th>
                        <th>课程代码</th>
                        <th class="course-name">课程名称</th>
                        <th>学分</th>
                        <th>上课地点</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="course in paginatedCourses" :key="course.id">
                        <td>{{ course.teacherId }}</td>
                        <td class="teacher-name">{{ course.teacher }}</td>
                        <td>{{ course.code }}</td>
                        <td class="course-name">{{ course.name }}</td>
                        <td>{{ course.credit }}</td>
                        <td>{{ course.className }}</td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div class="pagination-controls" v-if="filteredCourses.length > itemsPerPage">
            <button @click="prevPage" :disabled="currentPage === 1">上一页</button>
            <span> 第 {{ currentPage }} 页 / 共 {{ totalPages }} 页 </span>
            <button @click="nextPage" :disabled="currentPage === totalPages">下一页</button>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';


// 导入我们创建的 API 文件中的函数
// 📢 请根据您的实际项目路径调整这里的导入路径！
import { fetchTeacherCourses } from '@/api/AllteacherCourseApi.js';


// --- 响应式数据 ---
const allCourses = ref([]);
const searchTerm = ref('');
const selectedTerm = ref('');
const sortByField = ref('term');
const sortDirection = ref(1); // 1 for ascending, -1 for descending
const isLoading = ref(false);
const errorMessage = ref('');

// --- 分页数据 ---
const currentPage = ref(1);
const itemsPerPage = 15; // 每页显示数量

// --- 计算属性 ---

// 1. 获取所有可选学期
const availableTerms = computed(() => {
    // 从 allCourses 中提取并去重
    const terms = allCourses.value.map(course => course.term).filter(t => t); // 过滤掉可能的 undefined 或 null
    return [...new Set(terms)].sort().reverse(); // 按学期倒序排列
});

// 2. 过滤和排序课程 (这部分逻辑保持不变，因为过滤和排序是在前端处理的)
const filteredCourses = computed(() => {
    // 🌟 修正：确保 filtered 变量被正确初始化
    let filtered = allCourses.value;

    // A. 筛选学期 
    if (selectedTerm.value) {
        filtered = filtered.filter(course => course.term === selectedTerm.value);
    }

    // B. 筛选搜索词 
    if (searchTerm.value) {
        const searchLower = searchTerm.value.toLowerCase();
        filtered = filtered.filter(course =>
            // 修正字段名以匹配后端：'teacherName' -> 'teacher', 'courseName' -> 'name'
            (course.teacher && course.teacher.toLowerCase().includes(searchLower)) ||
            (course.teacherId && course.teacherId.toLowerCase().includes(searchLower)) ||
            (course.name && course.name.toLowerCase().includes(searchLower))
        );
    }

    // C. 排序 (这里也需要您之前应用的字段名修正，以确保排序正常工作)
    return filtered.sort((a, b) => {
        // 确保你修正了 sortByField 的值（如 'teacherName' 对应 'teacher'）
        const aValue = a[sortByField.value];
        const bValue = b[sortByField.value];
        // ... (其余不变)
    });
});

// 3. 分页逻辑
const totalPages = computed(() => {
    return Math.ceil(filteredCourses.value.length / itemsPerPage);
});

const paginatedCourses = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return filteredCourses.value.slice(start, end);
});


// --- 方法 ---

// 1. 排序函数 (保持不变)
const sortBy = (field) => {
    // 内部 logic 不需要改，因为它会修改 sortByField.value，但我们知道它对应实际的后端字段
    if (sortByField.value === field) {
        sortDirection.value = -sortDirection.value;
    } else {
        sortByField.value = field;
        sortDirection.value = 1;
    }
    currentPage.value = 1;
};

// 2. 分页函数 (保持不变)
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

// 3. 加载课程数据 (调用 API)
const loadCourses = async () => {
    isLoading.value = true;
    errorMessage.value = '';
    currentPage.value = 1;

    try {
        // 调用 API，因为您的 API 已经返回了 courses 数组，所以这里直接接收
        const courseArray = await fetchTeacherCourses(selectedTerm.value, searchTerm.value);

        // 🌟 核心修正：直接将 API 返回的数组赋值给 allCourses.value
        allCourses.value = courseArray;

        if (allCourses.value.length === 0) {
            errorMessage.value = '未找到任何课程记录。';
        } else {
            // 如果成功加载了数据，清除可能存在的错误信息
            errorMessage.value = '';
        }

    } catch (err) {
        console.error('Failed to load courses:', err);
        // 使用 API 抛出的错误信息
        errorMessage.value = err.message || '加载教师授课信息失败，请联系管理员。';
        allCourses.value = [];

    } finally {
        isLoading.value = false;
    }
};

// --- 侦听器 (可选优化) ---
// 侦听搜索词变化，自动加载数据
 watch([selectedTerm, searchTerm], () => {
     loadCourses();
 });


// --- 生命周期钩子 ---
onMounted(() => {
    loadCourses(); // 页面加载时自动获取数据
});
</script>

<style scoped>
/* 样式部分保持不变 */
/* ... 省略样式代码 ... */
.teacher-course-query-container {
    padding: 30px;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.page-title {
    color: #34495e;
    margin-bottom: 25px;
    border-bottom: 2px solid #e74c3c;
    /* 突出教务处主题色 */
    padding-bottom: 10px;
    font-weight: 600;
}

/* --- 搜索控制区域 --- */
.controls {
    display: flex;
    gap: 15px;
    margin-bottom: 25px;
    align-items: center;
}

.term-select,
.search-input {
    padding: 10px 15px;
    border: 1px solid #ccc;
    border-radius: 5px;
    transition: border-color 0.3s;
}

.search-input {
    flex-grow: 1;
    /* 搜索框占据更多空间 */
    max-width: 400px;
}

.search-input:focus,
.term-select:focus {
    border-color: #e74c3c;
    outline: none;
}

.refresh-button {
    padding: 10px 20px;
    background-color: #e74c3c;
    /* 教务处主题色 */
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.3s;
    flex-shrink: 0;
}

.refresh-button:hover:not(:disabled) {
    background-color: #c0392b;
}

.refresh-button:disabled {
    background-color: #f0c3bd;
    cursor: not-allowed;
}

/* --- 表格样式 --- */
.table-wrapper {
    overflow-x: auto;
}

.course-table {
    width: 100%;
    border-collapse: collapse;
    min-width: 900px;
}

.course-table th,
.course-table td {
    padding: 12px 15px;
    text-align: left;
    border-bottom: 1px solid #ecf0f1;
}

.course-table th {
    background-color: #f8f9fa;
    color: #7f8c8d;
    font-weight: 600;
    font-size: 14px;
}

.sortable {
    cursor: pointer;
}

.course-table tbody tr:hover {
    background-color: #f4f6f7;
}

.teacher-name {
    font-weight: bold;
    color: #2980b9;
}

/* --- 提示信息 --- */
.loading-message,
.error-message,
.no-data-message {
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