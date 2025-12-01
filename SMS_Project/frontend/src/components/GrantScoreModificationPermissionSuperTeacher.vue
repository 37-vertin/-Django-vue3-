<template>
    <div class="permission-grant-container">
        <h2 class="page-title">🔑 教师成绩修改权限管理</h2>

        <div class="form-panel">
            <div class="search-selection-area course-select-area">
                <label for="course-select">选择需要授权的课程:</label>
                <select id="course-select" v-model="selectedCourseId" class="search-input">
                    <option :value="null">-- 请选择课程 --</option>
                    <option v-for="course in allCourses" :key="course.id" :value="course.id">
                        [{{ course.id }}] {{ course.name }}
                    </option>
                </select>
                <div v-if="selectedCourseId" class="course-status-display">
                    当前状态:
                    <span :class="['status-value', courseStatus.isLocked ? 'denied' : 'granted']">
                        {{ courseStatus.isLocked ? '🔒 已锁定' : '🔓 未锁定' }}
                    </span>
                    <span v-if="courseStatus.isLocked" style="margin-left: 10px;">(只有锁定状态下授权才有意义)</span>
                </div>
            </div>

            <div class="search-selection-area" :class="{ 'disabled-area': !selectedCourseId }">
                <label for="teacher-search">搜索并选择教师 (普通教师):</label>
                <div class="search-input-group">
                    <input id="teacher-search" type="text" v-model="searchQuery" placeholder="输入教师工号或姓名..."
                        class="search-input" @input="filterTeachers" @focus="showDropdown = true"
                        @blur="setTimeout(() => { showDropdown = false; }, 200)" :disabled="!selectedCourseId" />

                    <ul class="dropdown-list" v-if="showDropdown && filteredTeachers.length">
                        <li v-for="teacher in filteredTeachers" :key="teacher.id"
                            @mousedown.prevent="selectTeacher(teacher)">
                            [{{ teacher.id }}] {{ teacher.name }} ({{ teacher.department }})
                        </li>
                    </ul>
                    <div class="dropdown-list no-results"
                        v-else-if="showDropdown && !filteredTeachers.length && searchQuery">
                        没有找到匹配的教师。
                    </div>
                </div>
            </div>

            <div v-if="selectedTeacher.id && selectedCourseId" class="teacher-info-panel">
                <h3>选定教师：{{ selectedTeacher.name }} ({{ selectedTeacher.id }})</h3>
                <p class="teacher-department">所属部门：{{ selectedTeacher.department }}</p>

                <div class="permission-status">
                    <span class="status-label">针对课程 **[{{ selectedCourseId }}]** 的权限状态:</span>
                    <span :class="['status-value', { 'granted': hasPermission, 'denied': !hasPermission }]">
                        {{ hasPermission ? '✅ 已授权' : '❌ 未授权' }}
                        <span v-if="hasPermission" style="font-weight: normal;">(被授权人: {{
                            courseStatus.overrideTeacherName || selectedTeacher.name }})</span>
                    </span>
                    <span v-if="courseStatus.overrideTeacherId && courseStatus.overrideTeacherId !== selectedTeacher.id"
                        class="status-warning">
                        注意：当前课程已授权给其他教师。赋予权限将覆盖现有授权。
                    </span>
                </div>

                <div class="action-buttons">
                    <button @click="grantPermission" :disabled="hasPermission || isProcessing || !courseStatus.isLocked"
                        class="grant-btn">
                        {{ isProcessing ? '处理中...' : '赋予修改权限' }}
                    </button>
                    <button @click="revokePermission" :disabled="!hasPermission || isProcessing" class="revoke-btn">
                        {{ isProcessing ? '处理中...' : '撤销修改权限' }}
                    </button>
                </div>
                <p v-if="!courseStatus.isLocked" class="lock-hint">
                    提示：当前课程成绩未锁定，无需特殊权限即可修改。
                </p>
            </div>

            <p v-else class="no-selection-message">
                请先选择课程，再选择一位需要管理权限的教师。
            </p>
        </div>

        <p v-if="message" :class="['system-message', { 'success': isSuccess, 'error': !isSuccess }]">{{ message }}</p>

    </div>
</template>

<script setup>
import { onMounted, ref, computed, watch } from 'vue';
// 导入 SuperTeacherPermissionApi 中的 API 函数
import {
    fetchAllTeachers,
    fetchCourseOverrideStatus,
    grantOverridePermissionApi,
    revokeOverridePermissionApi,
} from '@/api/SuperTeacherPermissionApi'; // 假设 SuperTeacherPermissionApi.js 路径

// 假设导入获取所有课程的 API (您可能需要创建这个 API)
// 假设 fetchAllManageableCourses 存在于 AllteacherCourseApi.js 中
import { fetchTeacherCourses as fetchAllManageableCourses } from '@/api/AllteacherCourseApi';

// 🚨 关键：假设当前登录的超级教师ID
const SUPER_TEACHER_ID = 'ST001';

// --- 响应式数据 ---
const allTeachers = ref([]); // 所有教师列表
const allCourses = ref([]); // 所有可授权课程列表
const searchQuery = ref('');
const selectedTeacher = ref({});
const selectedCourseId = ref(null); // 课程 ID
const courseStatus = ref({
    isLocked: false,
    overrideTeacherId: null,
    overrideTeacherName: null
}); // 课程授权状态
const showDropdown = ref(false); // 关键修正 C: 控制下拉列表的显示/隐藏
const isProcessing = ref(false);
const message = ref('');
const isSuccess = ref(true);

// --- 计算属性 ---

// 根据搜索查询过滤教师列表
const filteredTeachers = computed(() => {
    if (!searchQuery.value) return [];

    const query = searchQuery.value.toLowerCase();

    // 过滤逻辑：匹配 ID 或 Name
    return allTeachers.value.filter(teacher =>
        teacher.id.toLowerCase().includes(query) ||
        teacher.name.toLowerCase().includes(query)
    ).slice(0, 5);
});

// 当前选定教师是否拥有当前选定课程的权限
const hasPermission = computed(() => {
    // 检查 courseStatus 中的 overrideTeacherId 是否与选定教师的 ID 匹配
    return selectedTeacher.value.id &&
        courseStatus.value.overrideTeacherId === selectedTeacher.value.id;
});

// --- 监听器 ---

// 1. 监听课程选择变化，加载课程状态
watch(selectedCourseId, (newCourseId) => {
    if (newCourseId) {
        loadCourseStatus(newCourseId);
        selectedTeacher.value = {};
        message.value = '';
        // 关键：清空搜索框，但保留 showDropdown 状态（直到 blur）
        searchQuery.value = '';
    } else {
        courseStatus.value = { isLocked: false, overrideTeacherId: null, overrideTeacherName: null };
    }
});

// 2. 监听教师选择变化，重新检查权限状态
watch(() => selectedTeacher.value.id, () => {
    if (selectedCourseId.value) {
        // 当选定教师变化时，重新加载状态以更新 UI 上的 'hasPermission'
        loadCourseStatus(selectedCourseId.value);
        message.value = '';
    }
});


// --- 方法 ---

/**
 * 加载所有教师列表和可管理课程列表
 */
const loadInitialData = async () => {
    isProcessing.value = true;
    message.value = '';

    let teacherResponse;
    let courses = [];

    try {
        // 1. 加载所有教师
        teacherResponse = await fetchAllTeachers(SUPER_TEACHER_ID);

        // 检查 teacherResponse 是否为数组
        let teachersArray = Array.isArray(teacherResponse)
            ? teacherResponse
            : (teacherResponse && (teacherResponse.teachers || teacherResponse.data)) || [];

        if (!Array.isArray(teachersArray)) {
            throw new Error('API返回的教师数据格式错误，期望一个列表 (或包含在 "data"/"teachers" 键中)。');
        }

        // 映射教师数据
        allTeachers.value = teachersArray.map(t => ({
            id: t.teacher_id,
            name: t.teacher_name,
            department: t.department
        }));

        // 2. 加载可管理课程 
        courses = await fetchAllManageableCourses('', '');

        // 3. 映射课程数据
        allCourses.value = courses.map(c => ({
            id: c.id,
            name: c.name
        }));

    } catch (error) {
        console.error("加载初始数据失败:", error);
        message.value = `初始化数据加载失败：${error.message}`;
        isSuccess.value = false;
    } finally {
        isProcessing.value = false;
    }
};
/**
 * 根据 courseId 加载课程的锁定状态和授权信息
 */
const loadCourseStatus = async (courseId) => {
    if (!courseId) return;

    try {
        // 传入 SUPER_TEACHER_ID
        const statusData = await fetchCourseOverrideStatus(courseId, SUPER_TEACHER_ID);
        courseStatus.value = statusData;
    } catch (error) {
        console.error("加载课程状态失败:", error);
        // 如果失败，清空状态并显示错误
        courseStatus.value = { isLocked: false, overrideTeacherId: null, overrideTeacherName: null };
        message.value = `加载课程状态失败：${error.message}`;
        isSuccess.value = false;
    }
};

// 搜索时，清空消息并显示下拉列表
const filterTeachers = () => {
    message.value = '';
    // 如果用户开始输入，强制显示下拉列表
    showDropdown.value = true;
};

// 选中一个教师
const selectTeacher = (teacher) => {
    selectedTeacher.value = {
        id: teacher.id,
        name: teacher.name,
        department: teacher.department
    };
    // 确保输入框显示选定的教师信息
    searchQuery.value = `${teacher.name} (${teacher.id})`;

    // 关键修正 D: 选中后手动关闭下拉列表，避免使用 setTimeout 清空 searchQuery
    showDropdown.value = false;

    message.value = '';
};

/**
 * 权限操作的实际 API 调用函数
 */
const handlePermissionChange = async (actionType) => {
    if (!selectedTeacher.value.id || !selectedCourseId.value) return;

    isProcessing.value = true;
    message.value = '';

    try {
        let response;
        if (actionType === 'grant') {
            response = await grantOverridePermissionApi(
                SUPER_TEACHER_ID,
                selectedCourseId.value,
                selectedTeacher.value.id
            );
        } else {
            response = await revokeOverridePermissionApi(
                SUPER_TEACHER_ID,
                selectedCourseId.value
            );
        }

        // 成功提示
        isSuccess.value = true;
        message.value = response.message || `${selectedTeacher.value.name} (${selectedTeacher.value.id}) 的权限已成功${actionType === 'grant' ? '赋予' : '撤销'}。`;

        // 成功后重新加载课程状态，更新 UI
        await loadCourseStatus(selectedCourseId.value);

    } catch (error) {
        console.error("Permission update failed:", error);
        isSuccess.value = false;
        message.value = error.message || `权限操作失败。请检查系统日志。`;
    } finally {
        isProcessing.value = false;
    }
};

// 赋予权限
const grantPermission = () => {
    // 只有课程锁定时，赋予权限才有意义
    if (!courseStatus.value.isLocked) {
        message.value = "错误：当前课程成绩未锁定，无需赋予特殊修改权限。";
        isSuccess.value = false;
        return;
    }
    handlePermissionChange('grant');
};

// 撤销权限
const revokePermission = () => {
    handlePermissionChange('revoke');
};

onMounted(() => {
    loadInitialData();
});
</script>

<style scoped>
/* ... CSS 样式保持不变 ... */
/* 只需要新增 .disabled-area 样式 */
.disabled-area {
    opacity: 0.5;
    pointer-events: none;
}

.course-status-display {
    margin-top: 10px;
    font-size: 14px;
    color: #34495e;
}

.status-warning {
    color: #e67e22;
    font-size: 14px;
    font-weight: 500;
}

.lock-hint {
    color: #3498db;
    font-style: italic;
    margin-top: 15px;
    padding-top: 10px;
    border-top: 1px dashed #ecf0f1;
}

/* 其他 CSS 样式保持不变 */
.permission-grant-container {
    padding: 30px;
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.page-title {
    color: #34495e;
    margin-bottom: 30px;
    border-bottom: 2px solid #e74c3c;
    padding-bottom: 10px;
    font-weight: 600;
}

.form-panel {
    border: 1px solid #ddd;
    padding: 30px;
    border-radius: 8px;
    background-color: #fcfcfc;
}

.search-selection-area {
    margin-bottom: 40px;
    position: relative;
}

.search-input-group {
    position: relative;
    width: 400px;
    max-width: 100%;
}

.search-input {
    padding: 12px 15px;
    border: 1px solid #ccc;
    border-radius: 5px;
    width: 100%;
    box-sizing: border-box;
}

.dropdown-list {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    z-index: 10;
    list-style: none;
    padding: 0;
    margin-top: 5px;
    background: white;
    border: 1px solid #e74c3c;
    border-radius: 5px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    max-height: 200px;
    overflow-y: auto;
}

.dropdown-list li {
    padding: 10px 15px;
    cursor: pointer;
    border-bottom: 1px solid #eee;
}

.dropdown-list li:hover {
    background-color: #fde8e8;
    color: #e74c3c;
}

.no-results {
    padding: 10px 15px;
    color: #777;
    border: 1px solid #ccc;
    background: #f9f9f9;
}

.teacher-info-panel {
    border-top: 1px solid #eee;
    padding-top: 30px;
}

.teacher-info-panel h3 {
    color: #2c3e50;
    margin-bottom: 10px;
    font-size: 20px;
}

.permission-status {
    display: flex;
    flex-direction: column;
    /* 调整为垂直布局，适应多行信息 */
    align-items: flex-start;
    gap: 5px;
    margin: 20px 0;
    padding: 15px;
    background-color: #f0f0f0;
    border-radius: 5px;
}

.status-label {
    font-weight: 500;
    color: #555;
}

.status-value {
    font-weight: bold;
    padding: 5px 10px;
    border-radius: 4px;
    font-size: 16px;
}

.status-value.granted {
    background-color: #e8f5e9;
    color: #27ae60;
}

.status-value.denied {
    background-color: #fbe6e6;
    color: #e74c3c;
}

.action-buttons {
    display: flex;
    gap: 15px;
    margin-top: 25px;
}

.grant-btn,
.revoke-btn {
    padding: 12px 25px;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 0.3s;
    font-size: 16px;
    font-weight: 600;
}

.grant-btn {
    background-color: #2ecc71;
}

.grant-btn:hover:not(:disabled) {
    background-color: #27ae60;
}

.revoke-btn {
    background-color: #95a5a6;
}

.revoke-btn:hover:not(:disabled) {
    background-color: #7f8c8d;
}

.grant-btn:disabled,
.revoke-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.no-selection-message {
    padding: 30px;
    text-align: center;
    color: #95a5a6;
    font-style: italic;
}

.system-message {
    margin-top: 30px;
    padding: 15px;
    border-radius: 5px;
    font-weight: 500;
    text-align: center;
}

.system-message.success {
    background-color: #e8f5e9;
    color: #27ae60;
    border: 1px solid #a5d6a7;
}

.system-message.error {
    background-color: #fbe6e6;
    color: #e74c3c;
    border: 1px solid #ef9a9a;
}
</style>