<template>
    <div class="info-card-container">
        <div class="info-card">
            <h2 class="card-title teacher-color">教师个人信息</h2>

            <div v-if="isLoading" class="loading-message teacher-color">
                <div class="spinner teacher-spinner"></div>
                正在努力加载您的个人信息...
            </div>
            <div v-else-if="errorMessage" class="error-message">
                错误：{{ errorMessage }}
            </div>

            <div class="info-table-wrapper" v-else>
                <div class="info-table">
                    
                    <div class="table-row">
                        <div class="table-label">姓 名</div>
                        <div class="table-value">{{ teacherInfo.name }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">工 号</div>
                        <div class="table-value">{{ teacherInfo.employeeId }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">职 称</div>
                        <div class="table-value">{{ teacherInfo.title }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">学 院/系</div>
                        <div class="table-value">{{ teacherInfo.department }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">研究方向</div>
                        <div class="table-value">{{ teacherInfo.researchArea || '暂无' }}</div>
                    </div>

                    <div class="table-row">
                        <div class="table-label">邮 箱</div>
                        <div class="table-value">{{ teacherInfo.email }}</div>
                    </div>

                    <div class="table-row last-row">
                        <div class="table-label">电 话</div>
                        <div class="table-value">{{ teacherInfo.phone }}</div>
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
// 导入新的 API 函数
import { fetchTeacherInfoByEmployeeId } from '@/api/teacherInfoApi.js';

const authStore = useAuthStore();
// 假设教师登录后，currentId 存储的是其 teacher_id (工号)
const { currentId } = storeToRefs(authStore);

// 初始化教师信息字段
const teacherInfo = ref({
    name: 'N/A',
    employeeId: 'N/A',
    title: 'N/A',
    department: 'N/A',
    researchArea: 'N/A',
    email: 'N/A',
    phone: 'N/A',
});

const isLoading = ref(false);
const errorMessage = ref('');

/**
 * 根据 currentId 加载教师个人信息
 */
const loadTeacherInfo = async () => {
    if (!currentId.value) {
        errorMessage.value = '请登录以获取您的个人信息。';
        console.warn('TeacherInfo: 工号缺失，无法加载信息。');
        teacherInfo.value.employeeId = 'N/A';
        isLoading.value = false;
        return;
    }

    isLoading.value = true;
    errorMessage.value = '';

    try {
        const data = await fetchTeacherInfoByEmployeeId(currentId.value);

        // 使用后端返回的字段名填充 (我们假设后端 views.py 已经将数据库字段映射为驼峰命名法)
        teacherInfo.value = {
            name: data.name || '未提供',
            employeeId: data.employeeId || currentId.value,
            title: data.title || '未提供',
            department: data.department || '未提供',
            researchArea: data.researchArea || '未提供',
            email: data.email || '未提供',
            phone: data.phone || '未提供',
        };
    } catch (error) {
        console.error('Failed to load teacher info:', error);

        const errorMsg = error.message || '加载个人信息失败，请检查网络或后端服务。';
        errorMessage.value = errorMsg;

        // 发生错误时，将信息重置为错误提示状态
        teacherInfo.value = {
            name: '加载失败', employeeId: currentId.value || 'N/A', title: '加载失败', department: '加载失败',
            researchArea: '加载失败', email: '加载失败', phone: '加载失败',
        };

    } finally {
        isLoading.value = false;
    }
};

// 监听 currentId 的变化 (自动加载)
watch(currentId, (newId) => {
    if (newId) {
        console.log(`TeacherInfo: 检测到工号(${newId})加载完毕。自动加载个人信息。`);
        loadTeacherInfo();
    } else {
        // 退出登录时清除数据和错误信息
        teacherInfo.value = {
            name: 'N/A', employeeId: 'N/A', title: 'N/A', department: 'N/A',
            researchArea: 'N/A', email: 'N/A', phone: 'N/A',
        };
        errorMessage.value = '';
    }
}, { immediate: true });
</script>

<style scoped>
/* ------------------------------------------- */
/* 样式部分 (基于学生组件样式，但使用教师主题色 #1a73e8 蓝色) */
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
    color: #1a73e8; /* 教师主题色：蓝色 */
    margin-bottom: 30px;
    border-bottom: 3px solid #1a73e8; /* 教师主题色：蓝色 */
    padding-bottom: 12px;
    font-size: 24px;
}

/* --- 信息表格布局 --- */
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
    background-color: #e8eff9; /* 浅蓝色背景 */
    color: #1a73e8; /* 蓝色字体 */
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
    border: 4px solid rgba(26, 115, 232, 0.2); /* 蓝色透明边框 */
    border-top: 4px solid #1a73e8; /* 蓝色实线 */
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