<template>
    <div class="score-override-container">
        <h2 class="page-title">⚠️ 课程成绩特殊修改界面 (需特殊权限)</h2>

        <div class="permission-status-panel">
            <div v-if="!selectedCourseId" class="permission-alert info">
                请先选择一门课程来检查您的修改权限。
            </div>
            <div v-else-if="isLoading" class="permission-alert info">
                正在加载课程和权限信息...
            </div>
            <div v-else-if="!hasOverridePermission" class="permission-alert error">
                ❌ 提示：您当前**不具备**修改该课程锁定成绩的特殊权限。请联系超级教师授权。
            </div>
            <div v-else class="permission-alert success">
                ✅ 提示：您已获得修改该课程锁定成绩的特殊权限，请谨慎操作并填写原因。
            </div>

            <div class="search-selection-area">
                <div class="form-group course-selection-group">
                    <label for="course-select">选择课程实例 (含ID):</label>
                    <select id="course-select" v-model="selectedCourseId" @change="fetchOverrideStatus"
                        :disabled="!isReady || isLoading" class="course-select">
                        <option value="">-- 选择课程 --</option>
                        <option v-for="course in allCourses" :key="course.id" :value="course.id">
                            [{{ course.id }}] {{ course.name }} ({{ course.className || '未分班' }})
                        </option>
                    </select>
                </div>
            </div>
        </div>

        <div v-if="selectedCourseId && hasOverridePermission" class="main-content-panel">
            <div class="search-section">
                <h3>🔍 学生查找</h3>
                <div class="form-row">
                    <div class="form-group student-search-group">
                        <label for="student-search">搜索学生:</label>
                        <input id="student-search" type="text" v-model="studentSearchQuery" placeholder="学号或姓名..." />
                    </div>
                </div>

                <button @click="searchStudentScore" :disabled="!studentSearchQuery || isLoading || isSubmitting"
                    class="search-btn">
                    搜索学生成绩
                </button>
            </div>

            <div v-if="foundStudent.studentId" class="modification-section">
                <h3>✏️ 修改成绩</h3>
                <div class="student-info-display">
                    <p>学生: <span class="info-value">{{ foundStudent.studentName }} ({{ foundStudent.studentId }})</span>
                    </p>
                    <p>当前成绩: <span class="info-value">{{ foundStudent.originalScore }}</span></p>
                </div>

                <div class="form-row modification-row">
                    <div class="form-group">
                        <label for="new-score">新成绩:</label>
                        <input id="new-score" type="number" v-model.number="newScore" min="0" max="100" />
                        <span v-if="scoreError" class="validation-error">{{ scoreError }}</span>
                    </div>
                    <div class="form-group">
                        <label for="score-diff">分数变化:</label>
                        <span class="info-value score-diff"
                            :class="{ 'positive': scoreDiff > 0, 'negative': scoreDiff < 0 }">
                            {{ scoreDiff > 0 ? '+' : '' }}{{ scoreDiff }}
                        </span>
                    </div>
                </div>

                <div class="reason-group">
                    <label for="reason">修改原因 (必填，50字以上):</label>
                    <textarea id="reason" v-model="modificationReason"
                        :class="{ 'error-border': reasonError }"></textarea>
                    <span v-if="reasonError" class="validation-error">{{ reasonError }}</span>
                </div>

                <button @click="submitOverride" :disabled="!isModificationValid || isSubmitting" class="submit-btn">
                    {{ isSubmitting ? '提交中...' : '提交特殊修改并重新锁定' }}
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { storeToRefs } from 'pinia';
// 假设您的 Auth Store 路径是正确的
import { useAuthStore } from '@/stores/authStore';

// 导入普通教师API
import {
    fetchTeacherCourses,
    fetchStudentScoresByCourseId,
    updateStudentScore // 包含 teacherId 和 reason 的特殊修改函数
} from '@/api/teacherApi.js';

// 🎯 导入新的权限检查API (根据您的要求命名)
import { checkOverridePermission } from '@/api/SuperTeacherPermissionApi.js';

// --- 状态定义 ---
const authStore = useAuthStore();
// ⚠️ 确保从 store 正确获取当前教师 ID
const { currentId } = storeToRefs(authStore);
const teacherId = currentId.value || 'T001'; // 使用默认值 T001 作为测试

const isReady = ref(false);
const isLoading = ref(false);
const isSubmitting = ref(false);

const allCourses = ref([]);
const selectedCourseId = ref('');
const studentSearchQuery = ref('');

// 权限状态 (现在由 checkOverridePermission 独立获取)
const hasOverridePermission = ref(false);

// 学生信息
const foundStudent = ref({
    studentId: null,
    studentName: '',
    originalScore: null,
    courseId: null,
});

// 修改数据
const newScore = ref(null);
const modificationReason = ref('');

// 校验错误
const scoreError = ref('');
const reasonError = ref('');

// --- 计算属性 ---

// 1. 分数变化计算
const scoreDiff = computed(() => {
    if (newScore.value === null || foundStudent.value.originalScore === null) return 0;
    return Number(newScore.value) - Number(foundStudent.value.originalScore);
});

// 2. 提交校验
const isModificationValid = computed(() => {
    if (!foundStudent.value.studentId || isSubmitting.value) return false;

    // 校验原因
    /* if (modificationReason.value.length < 50) {
        reasonError.value = '修改原因必须填写且不少于 50 字。';
        return false;
    } else {
        reasonError.value = '';
    } */

    // 校验分数
    if (newScore.value === null || isNaN(newScore.value) || newScore.value < 0 || newScore.value > 100) {
        scoreError.value = '成绩必须在 0-100 之间。';
        return false;
    } else {
        scoreError.value = '';
    }

    // 校验是否有实际修改
    if (newScore.value === foundStudent.value.originalScore) {
        scoreError.value = '新成绩与原成绩相同，无需修改。';
        return false;
    }

    return true;
});


// --- 方法 ---

// 1. 初始化加载课程列表 (调用 teacherApi.js)
const fetchCourses = async () => {
    isLoading.value = true;
    try {
        const courses = await fetchTeacherCourses(teacherId);
        allCourses.value = courses.map(c => ({
            id: c.id,
            name: c.name,
            className: c.className
        }));
        isReady.value = true;
    } catch (error) {
        alert(`加载课程列表失败: ${error.message}`);
        console.error(error);
    } finally {
        isLoading.value = false;
    }
};

// 2. 🎯 独立检查权限状态 (调用 SuperTeacherPermissionApi.js)
const fetchOverrideStatus = async () => {
    // 每次切换课程，重置学生数据和权限状态
    hasOverridePermission.value = false;
    foundStudent.value = { studentId: null, studentName: '', originalScore: null, courseId: null };
    newScore.value = null;
    modificationReason.value = '';
    reasonError.value = '';
    scoreError.value = '';

    if (!selectedCourseId.value) return;

    isLoading.value = true;
    try {
        // 调用 checkOverridePermission API 独立检查权限
        const hasPermission = await checkOverridePermission(teacherId, selectedCourseId.value);
        hasOverridePermission.value = hasPermission;

    } catch (error) {
        console.error("检查权限失败:", error);
        hasOverridePermission.value = false;
    } finally {
        isLoading.value = false;
    }
};


// 3. 搜索学生成绩并填充信息 (调用 teacherApi.js)
const searchStudentScore = async () => {
    if (!selectedCourseId.value || !studentSearchQuery.value) return;
    if (!hasOverridePermission.value) {
        alert("您没有修改该课程成绩的权限。");
        return;
    }

    isLoading.value = true;
    // 重置数据
    foundStudent.value = { studentId: null, studentName: '', originalScore: null, courseId: null };
    newScore.value = null;
    modificationReason.value = '';
    reasonError.value = '';
    scoreError.value = '';

    try {
        // 调用 fetchStudentScoresByCourseId 获取学生数据
        const response = await fetchStudentScoresByCourseId(selectedCourseId.value);

        // ⚠️ 模拟从列表中查找学生
        const student = response.students.find(s =>
            String(s.studentId) === studentSearchQuery.value ||
            (s.studentName && s.studentName.includes(studentSearchQuery.value))
        );

        if (student) {
            foundStudent.value = {
                studentId: student.studentId,
                studentName: student.studentName,
                // ⚠️ 假设后端返回的字段是 score
                originalScore: Number(student.score),
                courseId: selectedCourseId.value,
            };
            newScore.value = Number(student.score); // 默认新成绩等于原成绩
            alert(`已找到学生 ${student.studentName} 的成绩。`);
        } else {
            alert("未找到匹配的学生成绩，或该学生未选修该课程。");
        }

    } catch (error) {
        alert(`查询失败: ${error.message}`);
        console.error(error);
    } finally {
        isLoading.value = false;
    }
};

// 4. 提交特殊修改 (调用 teacherApi.js 中带审计字段的函数)
const submitOverride = async () => {
    if (!isModificationValid.value) {
        alert("请完善表单内容并确保分数有修改。");
        return;
    }

    if (!hasOverridePermission.value) {
        alert("权限校验失败，请刷新页面。");
        return;
    }

    if (!confirm(`警告：您正在对锁定成绩进行特殊修改，操作后该课程成绩将重新锁定，您的授权将失效！\n确认提交吗？`)) {
        return;
    }

    isSubmitting.value = true;
    try {
        // 关键：调用 teacherApi.js 中新增的 updateStudentScore 并传递 teacherId 和 reason
        await updateStudentScore(
            foundStudent.value.studentId,
            foundStudent.value.courseId,
            newScore.value,
            teacherId,
            modificationReason.value
        );

        alert(`成绩修改成功！该课程成绩已重新锁定，您的特殊修改权限已自动失效。`);

        // 清理并刷新状态
        foundStudent.value = { studentId: null, studentName: '', originalScore: null, courseId: null };
        newScore.value = null;
        modificationReason.value = '';
        // 重新检查权限状态，此时 hasOverridePermission 应该被后端设置为 false
        await fetchOverrideStatus();

    } catch (error) {
        alert(`提交修改失败: ${error.message}`);
        console.error(error);
    } finally {
        isSubmitting.value = false;
    }
};


onMounted(() => {
    fetchCourses();
});
</script>

<style scoped>
.score-override-container {
    padding: 30px;
    background-color: #f8f9fa;
    min-height: 80vh;
}

.page-title {
    color: #34495e;
    border-bottom: 2px solid #e74c3c;
    padding-bottom: 10px;
    margin-bottom: 30px;
}

/* --- 权限状态/课程选择区 --- */
.permission-status-panel {
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    padding: 20px;
    margin-bottom: 25px;
}

.permission-alert {
    padding: 15px;
    border-radius: 5px;
    margin-bottom: 15px;
    font-weight: 600;
}

.permission-alert.error {
    background-color: #fbe6e6;
    border: 1px solid #e74c3c;
    color: #c0392b;
}

.permission-alert.success {
    background-color: #e8f5e9;
    border: 1px solid #2ecc71;
    color: #27ae60;
}

.permission-alert.info {
    background-color: #eaf6ff;
    border: 1px solid #3498db;
    color: #2980b9;
}

.search-selection-area {
    padding-top: 10px;
}

.course-selection-group {
    max-width: 400px;
}

.form-group label {
    display: block;
    font-weight: 500;
    margin-bottom: 5px;
    color: #34495e;
}

.course-select {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #ccc;
    border-radius: 4px;
    font-size: 16px;
    box-sizing: border-box;
}

/* --- 主操作面板 --- */
.main-content-panel {
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    padding: 30px;
}

.search-section {
    border-bottom: 1px dashed #ddd;
    padding-bottom: 20px;
    margin-bottom: 20px;
}

.search-section h3 {
    color: #34495e;
    margin-top: 0;
    margin-bottom: 15px;
}

.form-row {
    display: flex;
    gap: 20px;
    margin-bottom: 15px;
}

.form-group {
    flex: 1;
}

.student-search-group input {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #ccc;
    border-radius: 4px;
    font-size: 16px;
    box-sizing: border-box;
}

.search-btn {
    padding: 10px 20px;
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.3s;
    font-weight: 600;
}

.search-btn:hover:not(:disabled) {
    background-color: #2980b9;
}

.search-btn:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
}

/* --- 修改区 --- */
.modification-section h3 {
    color: #e74c3c;
    margin-top: 0;
    margin-bottom: 15px;
}

.student-info-display {
    background-color: #fff3f2;
    padding: 15px;
    border: 1px dashed #e74c3c;
    border-radius: 4px;
    margin-bottom: 20px;
}

.student-info-display p {
    margin: 5px 0;
    color: #34495e;
    font-size: 15px;
}

.info-value {
    font-weight: 700;
    color: #2c3e50;
}

.modification-row {
    align-items: flex-end;
}

#new-score {
    width: 80px;
    text-align: center;
    font-size: 18px;
    font-weight: 700;
    color: #e74c3c;
}

.score-diff {
    font-size: 18px;
    font-weight: 700;
}

.score-diff.positive {
    color: #2ecc71;
}

.score-diff.negative {
    color: #e74c3c;
}

.validation-error {
    color: #e74c3c;
    font-size: 14px;
    margin-top: 5px;
    display: block;
}

.reason-group label {
    display: block;
    font-weight: 500;
    margin-bottom: 5px;
    color: #34495e;
}

.reason-group textarea {
    width: 100%;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 4px;
    resize: vertical;
    min-height: 100px;
    box-sizing: border-box;
    font-size: 14px;
}

.reason-group textarea.error-border {
    border-color: #e74c3c;
}

.submit-btn {
    margin-top: 20px;
    padding: 12px 30px;
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.3s;
    font-weight: 700;
    font-size: 16px;
}

.submit-btn:hover:not(:disabled) {
    background-color: #c0392b;
}

.submit-btn:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
}
</style>