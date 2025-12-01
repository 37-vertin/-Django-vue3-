<template>
    <div class="teacher-management-container">
        <h2 class="page-title">🧑‍🏫 我的授课与成绩管理</h2>

        <div class="main-content-layout">
            <div class="course-list-panel">
                <h3>我的课程列表</h3>
                <input type="text" v-model="courseSearchTerm" placeholder="搜索课程名称/代码/ID..."
                    class="course-search-input" />

                <ul class="course-selection-list">
                    <li v-for="course in filteredCourses" :key="course.id"
                        :class="{ active: selectedCourse.id === course.id }" @click="selectCourse(course)">
                        <div class="course-name-term">{{ course.name }} - ID: {{ course.id }}</div>
                        <div class="course-code">代码: {{ course.code }} | 班级: {{ course.className }}</div>
                    </li>
                    <li v-if="filteredCourses.length === 0" class="no-course">
                        {{ courseSearchTerm ? '未找到匹配课程。' : '当前暂无授课任务。' }}
                    </li>
                </ul>
            </div>

            <div class="student-scores-panel">
                <div v-if="selectedCourse.id" class="score-management-area">

                    <div class="panel-header">
                        <h4>
                            课程列表：
                            <span class="highlight-course">{{ selectedCourse.name }} ({{ selectedCourse.className
                            }})</span>
                            <span v-if="isCourseLocked" class="lock-status-tag locked">
                                🔒 成绩已锁定
                            </span>
                            <span v-else class="lock-status-tag unlocked">
                                🔓 成绩可编辑
                            </span>
                        </h4>

                        <div class="header-actions">
                            <button v-if="!isCourseLocked" @click="lockGrades" :disabled="isLoading" class="lock-btn">
                                提交并锁定所有成绩
                            </button>

                            <button @click="fetchStudentScores" :disabled="isLoading" class="refresh-btn">
                                {{ isLoading ? '加载中...' : '刷新学生名单' }}
                            </button>
                        </div>
                    </div>

                    <div class="student-table-controls">
                        <input type="text" v-model="studentSearchTerm" placeholder="按学生学号/姓名搜索..."
                            class="student-search-input" />
                    </div>

                    <div class="table-wrapper">
                        <table class="scores-table">
                            <thead>
                                <tr>
                                    <th>学号</th>
                                    <th>姓名</th>
                                    <th>学分</th>
                                    <th @click="sortBy('score')" class="sortable">成绩</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr v-for="student in paginatedStudents" :key="student.studentId">
                                    <td>{{ student.studentId }}</td>
                                    <td class="student-name-col">{{ student.studentName }}</td>
                                    <td>{{ student.credit }}</td>
                                    <td class="score-input-col">
                                        <input type="number" v-model.number="student.score" min="0" max="100"
                                            :disabled="isCourseLocked"
                                            :class="{ 'score-changed': student.isModified, 'fail-score': student.score < 60 && student.score !== null }" />
                                    </td>
                                </tr>
                                <tr v-if="paginatedStudents.length === 0 && !isLoading">
                                    <td colspan="4" class="no-data-message">
                                        {{ studentSearchTerm ? '未找到匹配学生。' : '该课程暂无学生选修。' }}
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>

                    <div class="pagination-controls" v-if="filteredStudents.length > itemsPerPage">
                        <button @click="prevPage" :disabled="currentPage === 1">上一页</button>
                        <span> 第 {{ currentPage }} 页 / 共 {{ totalPages }} 页 </span>
                        <button @click="nextPage" :disabled="currentPage === totalPages">下一页</button>
                    </div>

                </div>

                <div v-else class="initial-message">
                    <p>请在左侧选择一门课程，查看学生名单并录入成绩。</p>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '@/stores/authStore';

// 引入教师 API 函数 (假设 lockGradesApi 已经修改为发送批量数据)
import {
    fetchTeacherCourses as fetchCoursesApi,
    fetchStudentScoresByCourseId,
    lockGradesApi
} from '@/api/teacherApi.js';

// Initialize Pinia store and get reactive teacher ID
const authStore = useAuthStore();
const { currentId } = storeToRefs(authStore);
const teacherId = currentId.value;

if (!teacherId) {
    console.error("当前用户 ID 未找到，请确保已登录并身份为教师。");
}

const allCourses = ref([]);
const selectedCourse = ref({});
const studentScores = ref([]);

const courseSearchTerm = ref('');
const studentSearchTerm = ref('');
const isLoading = ref(false);

const sortByField = ref('studentId');
const sortDirection = ref(1);

const currentPage = ref(1);
const itemsPerPage = 15;

// 新增状态：当前课程的成绩是否已锁定
const isCourseLocked = ref(false);

// --- 计算属性 ---

// 1. 过滤教师自己的课程
const myCourses = computed(() => {
    return allCourses.value.filter(c => c.teacherId === teacherId);
});

// 2. 根据搜索词过滤课程列表
const filteredCourses = computed(() => {
    const query = courseSearchTerm.value.toLowerCase();
    if (!query) return myCourses.value;

    return myCourses.value.filter(course =>
        String(course.name).toLowerCase().includes(query) ||
        String(course.code).toLowerCase().includes(query) ||
        String(course.id).toLowerCase().includes(query)
    );
});

// 3. 过滤和排序学生列表
const filteredStudents = computed(() => {
    let filtered = studentScores.value;

    if (studentSearchTerm.value) {
        const query = studentSearchTerm.value.toLowerCase();
        filtered = filtered.filter(s =>
            String(s.studentName).toLowerCase().includes(query) ||
            String(s.studentId).includes(query)
        );
    }

    return filtered.sort((a, b) => {
        const aValue = a[sortByField.value] || 0;
        const bValue = b[sortByField.value] || 0;

        const valA = aValue === null ? (sortByField.value === 'score' ? -Infinity : aValue) : aValue;
        const valB = bValue === null ? (sortByField.value === 'score' ? -Infinity : bValue) : bValue;

        if (valA < valB) return -1 * sortDirection.value;
        if (valA > valB) return 1 * sortDirection.value;
        return 0;
    });
});

// 4. 分页逻辑
const totalPages = computed(() => {
    return Math.ceil(filteredStudents.value.length / itemsPerPage);
});

const paginatedStudents = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return filteredStudents.value.slice(start, end);
});


// --- Watchers ---
watch(studentScores.value, (newScores) => {
    newScores.forEach(student => {
        const currentScore = student.score === null ? null : Number(student.score);
        const initialScore = student.initialScore === null ? null : Number(student.initialScore);

        // 仅当新分数与初始分数不同时标记为已修改
        student.isModified = (currentScore !== initialScore && (currentScore !== null || initialScore !== null));
    });
}, { deep: true });

// --- 方法 ---

// 1. 获取教师课程列表 (初始加载)
const fetchTeacherCourses = async () => {
    if (!teacherId) {
        return;
    }
    isLoading.value = true;
    try {
        const rawCourses = await fetchCoursesApi(teacherId);
        allCourses.value = rawCourses;

        if (myCourses.value.length > 0) {
            selectCourse(myCourses.value[0]);
        }

    } catch (error) {
        console.error("加载教师课程失败:", error);
        alert(`加载课程列表失败: ${error.message || '网络或服务器错误'}`);
        allCourses.value = [];
    } finally {
        isLoading.value = false;
    }
};

// 2. 选中课程
const selectCourse = (course) => {
    if (selectedCourse.value.id !== course.id) {
        selectedCourse.value = course;
        studentScores.value = [];
        studentSearchTerm.value = '';
        currentPage.value = 1;
        fetchStudentScores();
    }
};

// 3. 获取选定课程的学生成绩列表 (读取锁定状态)
const fetchStudentScores = async () => {
    const courseId = selectedCourse.value.id;
    if (!courseId) return;

    isLoading.value = true;
    studentScores.value = [];
    isCourseLocked.value = false; // 重置锁定状态

    try {
        // 假设后端返回 { message, courseId, isLocked, students: [...] }
        const response = await fetchStudentScoresByCourseId(courseId);

        // 读取锁定状态
        isCourseLocked.value = response.isLocked;

        studentScores.value = response.students.map(s => {
            const scoreValue = s.score === null ? null : Number(s.score);
            return {
                ...s,
                score: scoreValue,
                initialScore: scoreValue,
                isModified: false,
                isSaving: false
            }
        });

    } catch (error) {
        console.error("加载学生列表失败:", error);
        alert(`加载学生列表失败: ${error.message || '网络或服务器错误'}`);
        studentScores.value = [];
        isCourseLocked.value = false;
    } finally {
        isLoading.value = false;
    }
};

// 4. 提交并锁定该课程的所有成绩 (批量更新逻辑)
const lockGrades = async () => {
    if (isCourseLocked.value) {
        alert("成绩已被锁定，无需重复操作。");
        return;
    }

    // 1. 校验所有学生的成绩
    const studentsToValidate = studentScores.value;
    const scoresToSubmit = [];

    for (const student of studentsToValidate) {
        const score = student.score;
        // 检查分数是否为空、不是数字、或超出 0-100 范围
        if (score === null || score === '' || isNaN(Number(score)) || Number(score) < 0 || Number(score) > 100) {
            alert(`错误：学生 ${student.studentName} (${student.studentId}) 的成绩无效。请检查所有分数是否在 0-100 之间，且不能为空。`);
            return; // 发现任何错误即退出
        }

        // 构建要提交的数据结构
        scoresToSubmit.push({
            studentId: student.studentId,
            score: Number(score) // 确保以 Number 类型提交
        });
    }

    if (!confirm(`警告：您确定要提交并锁定课程 ${selectedCourse.value.name} 的所有成绩吗？\n\n锁定后将无法在系统中修改！`)) {
        return;
    }

    const courseId = selectedCourse.value.id;
    if (!courseId || !teacherId) return;

    isLoading.value = true;

    try {
        // 🚨 关键：调用 lockGradesApi，传递所有分数记录到 /teacher/score/update/ 路由
        const response = await lockGradesApi(teacherId, courseId, scoresToSubmit);

        // 从后端响应中读取最终的锁定状态
        isCourseLocked.value = response.isLocked;

        // 成功后，更新前端状态
        if (isCourseLocked.value) {
            studentScores.value.forEach(s => {
                s.initialScore = s.score;
                s.isModified = false;
            });
            alert(`课程 ${selectedCourse.value.name} 的成绩已成功提交并锁定！`);
        } else {
            // 如果后端处理成功但isLocked返回false (理论上不应发生)
            alert(`成绩提交成功，但锁定状态更新失败。`);
        }

    } catch (error) {
        console.error("提交并锁定成绩失败:", error);
        // 尝试解析后端错误信息
        const errorMessage = error.message || '网络或服务器错误';
        alert(`提交并锁定成绩失败: ${errorMessage}`);
    } finally {
        isLoading.value = false;
    }
};


// 5. 保存单个学生成绩 - 函数已移除。


// 6. 排序函数
const sortBy = (field) => {
    if (sortByField.value === field) {
        sortDirection.value = -sortDirection.value;
    } else {
        sortByField.value = field;
        sortDirection.value = 1;
    }
    currentPage.value = 1;
};

// 7. 分页函数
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
    fetchTeacherCourses();
});
</script>

<style scoped>
/* 样式保持不变 */
.teacher-management-container {
    padding: 30px;
    background-color: #f8f9fa;
    min-height: calc(100vh - 40px);
}

.page-title {
    color: #34495e;
    margin-bottom: 25px;
    border-bottom: 2px solid #2980b9;
    padding-bottom: 10px;
    font-weight: 600;
}

.main-content-layout {
    display: flex;
    gap: 20px;
}

/* --- 1. 课程列表面板 (左侧) --- */
.course-list-panel {
    width: 300px;
    flex-shrink: 0;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    padding: 20px;
}

.course-list-panel h3 {
    margin-top: 0;
    color: #2980b9;
    padding-bottom: 10px;
    border-bottom: 1px solid #eee;
}

.course-search-input {
    width: 100%;
    padding: 8px;
    margin-bottom: 15px;
    border: 1px solid #ccc;
    border-radius: 4px;
    box-sizing: border-box;
}

.course-selection-list {
    list-style: none;
    padding: 0;
    max-height: 70vh;
    overflow-y: auto;
}

.course-selection-list li {
    padding: 12px 10px;
    margin-bottom: 5px;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.2s, border-left 0.2s;
    border-left: 4px solid transparent;
}

.course-selection-list li:hover {
    background-color: #f4f6f7;
}

.course-selection-list li.active {
    background-color: #e6f7ff;
    border-left: 4px solid #2980b9;
    font-weight: 600;
}

.course-name-term {
    font-size: 15px;
    color: #34495e;
}

.course-code {
    font-size: 12px;
    color: #7f8c8d;
    margin-top: 2px;
}

.no-course {
    color: #95a5a6;
    text-align: center;
    padding: 30px 10px;
    font-style: italic;
}


/* --- 2. 学生成绩面板 (右侧) --- */
.student-scores-panel {
    flex: 1;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    padding: 20px;
}

.initial-message {
    padding: 50px;
    text-align: center;
    color: #7f8c8d;
    font-size: 18px;
}



.panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 15px;
    border-bottom: 1px solid #eee;
    margin-bottom: 20px;
}

.panel-header h4 {
    margin: 0;
    font-size: 18px;
    color: #34495e;
}

.highlight-course {
    color: #2980b9;
    font-weight: 700;
}

.refresh-btn {
    padding: 8px 15px;
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.2s;
}

.refresh-btn:hover:not(:disabled) {
    background-color: #2980b9;
}

.refresh-btn:disabled {
    opacity: 0.7;
    cursor: not-allowed;
}

.student-table-controls {
    margin-bottom: 15px;
}

.student-search-input {
    padding: 8px 12px;
    border: 1px solid #ccc;
    border-radius: 4px;
    width: 250px;
}

/* --- 表格样式 --- */
.table-wrapper {
    overflow-x: auto;
}

.scores-table {
    width: 100%;
    border-collapse: collapse;
}

.scores-table th,
.scores-table td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #ecf0f1;
}

.scores-table th {
    background-color: #f8f9fa;
    color: #7f8c8d;
    font-size: 14px;
    cursor: pointer;
}

.scores-table tbody tr:hover {
    background-color: #f4f6f7;
}

.student-name-col {
    font-weight: 500;
    color: #34495e;
}

/* 成绩输入列 */
.score-input-col input {
    width: 60px;
    padding: 6px;
    text-align: center;
    border: 1px solid #ccc;
    border-radius: 4px;
    transition: border-color 0.2s, background-color 0.2s;
}

.score-input-col input:focus {
    border-color: #2980b9;
    outline: none;
    background-color: #f0f7ff;
}

.score-input-col input.score-changed {
    border-color: #f39c12;
    /* 黄色边框表示修改 */
    background-color: #fffde7;
}

.score-input-col input.fail-score {
    color: #e74c3c;
    /* 红色字体表示不及格 */
    font-weight: bold;
}

/* 保存按钮 */
.save-btn {
    padding: 6px 12px;
    background-color: #2ecc71;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.2s;
    font-size: 13px;
}

.save-btn:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
}

.save-btn:hover:not(:disabled) {
    background-color: #27ae60;
}

.save-btn.saving {
    background-color: #f39c12;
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

/* --- 锁定状态样式 (新增) --- */
.lock-status-tag {
    display: inline-block;
    padding: 4px 10px;
    margin-left: 15px;
    font-size: 14px;
    font-weight: 600;
    border-radius: 20px;
}

.lock-status-tag.locked {
    background-color: #e74c3c;
    /* 红色 */
    color: white;
}

.lock-status-tag.unlocked {
    background-color: #2ecc71;
    /* 绿色 */
    color: white;
}

.header-actions {
    display: flex;
    gap: 10px;
    align-items: center;
}

.lock-btn {
    padding: 8px 15px;
    background-color: #e67e22;
    /* 橙色警告 */
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.2s;
    font-weight: 500;
}

.lock-btn:hover:not(:disabled) {
    background-color: #d35400;
}
</style>