<template>
    <div class="info-card-container">
        <div class="info-card">
            <h2 class="card-title">学生个人信息</h2>

            <div v-if="isLoading" class="loading-message">
                <div class="spinner"></div>
                正在努力加载您的个人信息...
            </div>
            <div v-else-if="errorMessage" class="error-message">
                错误：{{ errorMessage }}
            </div>

            <div class="info-table-wrapper" v-else>
                <div class="info-table">
                    <div class="table-row">
                        <div class="table-label">姓 名</div>
                        <div class="table-value">{{ studentInfo.name }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">学 号</div>
                        <div class="table-value">{{ studentInfo.studentId }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">学 院</div>
                        <div class="table-value">{{ studentInfo.college }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">专 业</div>
                        <div class="table-value">{{ studentInfo.major }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">性 别</div>
                        <div class="table-value">{{ studentInfo.gender }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">入学年份</div>
                        <div class="table-value">{{ studentInfo.enrollmentYear }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">邮 箱</div>
                        <div class="table-value">{{ studentInfo.email }}</div>
                    </div>

                    <div class="table-row last-row">
                        <div class="table-label">电 话</div>
                        <div class="table-value">{{ studentInfo.phone }}</div>
                    </div>
                </div>
            </div>

        </div>
    </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '@/stores/authStore';
// 假设 API 函数已调整为仅接收 studentId
import { fetchStudentInfoByStudentId } from '@/api/infoApi.js';

const authStore = useAuthStore();
// 仅解构 currentId
const { currentId } = storeToRefs(authStore);

// 初始化学生信息为默认占位符
const studentInfo = ref({
    name: 'N/A',
    studentId: 'N/A',
    college: 'N/A',
    major: 'N/A',
    gender: 'N/A',
    enrollmentYear: 'N/A', // 对应后端 enrollmentyear
    email: 'N/A',
    phone: 'N/A',
});

const isLoading = ref(false);
const errorMessage = ref('');

/**
 * 根据 currentId 加载学生个人信息
 */
const loadStudentInfo = async () => {
    // 检查 ID 是否存在
    if (!currentId.value) {
        errorMessage.value = '请登录以获取您的个人信息。';
        console.warn('StudentInfo: 学号缺失，无法加载信息。');
        // 将 ID 重置为 N/A
        studentInfo.value.studentId = 'N/A';
        isLoading.value = false;
        return;
    }

    isLoading.value = true;
    errorMessage.value = '';

    try {
        const data = await fetchStudentInfoByStudentId(currentId.value);

        // 关键修正：确保使用后端返回的字段名 data.student_id 和 data.admission_year
        studentInfo.value = {
            name: data.name || '未提供',
            studentId: data.student_id || currentId.value, // 使用 data.student_id
            college: data.college || '未提供',
            major: data.major || '未提供',
            gender: data.gender || '未提供',
            enrollmentYear: data.admission_year || '未提供', // 使用 data.admission_year
            email: data.email || '未提供',
            phone: data.phone || '未提供',
        };
    } catch (error) {
        console.error('Failed to load student info:', error);

        // 尝试捕获 HTTP 404 (学生不存在) 或 500 (服务器错误)
        const errorMsg = error.message || '加载个人信息失败，请检查网络或后端服务。';
        errorMessage.value = errorMsg;

        // 发生错误时，将信息重置为错误提示状态
        studentInfo.value = {
            name: '加载失败', studentId: currentId.value || 'N/A', college: '加载失败', major: '加载失败',
            gender: '加载失败', enrollmentYear: '加载失败', email: '加载失败', phone: '加载失败',
        };

    } finally {
        isLoading.value = false;
    }
};

// 监听 currentId 的变化 (自动加载)
watch(currentId, (newId) => {
    if (newId) {
        console.log(`StudentInfo: 检测到学号(${newId})加载完毕。自动加载个人信息。`);
        loadStudentInfo();
    } else {
        // 退出登录时清除数据和错误信息
        studentInfo.value = {
            name: 'N/A', studentId: 'N/A', college: 'N/A', major: 'N/A',
            gender: 'N/A', enrollmentYear: 'N/A', email: 'N/A', phone: 'N/A',
        };
        errorMessage.value = '';
    }
}, { immediate: true });
</script>

<style scoped>
/* ------------------------------------------- */
/* 样式部分 (模拟表格) */
/* ------------------------------------------- */

.info-card-container {
    display: flex;
    justify-content: center;
    background-color: #f0f2f5;
    padding: 30px;
}

.info-card {
    width: 100%;
    max-width: 700px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    padding: 30px;
}

.card-title {
    text-align: center;
    color: #1abc9c;
    margin-bottom: 30px;
    border-bottom: 3px solid #1abc9c;
    padding-bottom: 12px;
    font-size: 24px;
}

/* --- 信息表格布局 (使用 Grid 模拟表格行) --- */
.info-table-wrapper {
    border: 1px solid #dcdcdc;
    border-radius: 8px;
    overflow: hidden;
}

.info-table {
    display: flex;
    flex-direction: column;
}

.table-row {
    display: flex;
    border-bottom: 1px solid #ededed;
}

.table-row:last-child {
    border-bottom: none;
}

.table-label,
.table-value {
    padding: 15px 20px;
    font-size: 16px;
    box-sizing: border-box;
    word-break: break-all;
    /* 确保长内容换行 */
}

.table-label {
    width: 130px;
    flex-shrink: 0;

    background-color: #f5f8fa;
    color: #555;
    font-weight: 600;
    border-right: 1px solid #e0e0e0;
}

.table-value {
    flex-grow: 1;
    background-color: white;
    color: #333;
}

/* --- 状态信息样式 --- */
.loading-message,
.error-message {
    padding: 20px;
    border-radius: 8px;
    margin: 20px 0;
    text-align: center;
    font-size: 16px;
    font-weight: 500;
}

.loading-message {
    background-color: #e8f5e9;
    color: #1abc9c;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
}

.error-message {
    background-color: #fbe6e6;
    color: #e74c3c;
    border: 1px solid #e74c3c60;
}

/* 简单的加载动画 */
.spinner {
    border: 4px solid rgba(27, 188, 156, 0.2);
    border-top: 4px solid #1abc9c;
    border-radius: 50%;
    width: 20px;
    height: 20px;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% {
        transform: rotate(0deg);
    }

    100% {
        transform: rotate(360deg);
    }
}
</style>