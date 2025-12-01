<template>
    <div class="info-card-container">
        <div class="info-card">
            <h2 class="card-title">教师信息详情</h2>

            <div v-if="isLoading" class="loading-message">
                <i class="fas fa-spinner fa-spin"></i> 正在加载您的个人信息...
            </div>

            <div v-else-if="errorMessage" class="error-message">
                错误：{{ errorMessage }}
            </div>

            <div v-else class="info-grid">
                <div class="grid-label">姓 名</div>
                <div class="grid-value">{{ teacherInfo.name }}</div>

                <div class="grid-label">职 称</div>
                <div class="grid-value">{{ teacherInfo.title }}</div>

                <div class="grid-label">学 院/系</div>
                <div class="grid-value">{{ teacherInfo.department }}</div>

                <div class="grid-label">工 号</div>
                <div class="grid-value">{{ teacherInfo.employeeId }}</div>

                <div class="grid-label">研究方向</div>
                <div class="grid-value research-area">{{ teacherInfo.researchArea }}</div>

                <div class="grid-label">邮 箱</div>
                <div class="grid-value">{{ teacherInfo.email }}</div>

                <div class="grid-label">电 话</div>
                <div class="grid-value">{{ teacherInfo.phone }}</div>
            </div>

        </div>
    </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { storeToRefs } from 'pinia';
// 📢 请确保您的 Pinia Store 路径正确
import { useAuthStore } from '@/stores/authStore';

// 导入 SuperTeacher API 函数 (使用我们之前定义的函数名)
// 📢 请确保您的 API 导入路径正确
import { fetchSuperTeacherInfo } from '../api/SuperTeacherInfoApi';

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
    // 检查 currentId 是否为有效值（例如：ST开头）
    if (!currentId.value || !String(currentId.value).toUpperCase().startsWith('ST')) {
        errorMessage.value = '请登录或您的工号无效，无法获取个人信息。';
        console.warn('TeacherInfo: 工号缺失或格式错误，无法加载信息。');
        teacherInfo.value.employeeId = currentId.value || 'N/A';
        isLoading.value = false;
        return;
    }

    isLoading.value = true;
    errorMessage.value = '';

    try {
        // 🌟 调用 SuperTeacher API 接口
        const data = await fetchSuperTeacherInfo(currentId.value);

        // 使用后端返回的字段名填充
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
        console.error('Failed to load super teacher info:', error);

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
}, {
    // immediate: true 确保在组件挂载时，如果 currentId 已经有值，会立即执行一次 loadTeacherInfo
    immediate: true
});
</script>

<style scoped>
/* ------------------------------------------- */
/* 样式部分 (保持简洁美观的表格样式) */
/* ------------------------------------------- */

.info-card-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 80vh;
    background-color: #f0f2f5;
    padding: 20px;
}

.info-card {
    width: 100%;
    max-width: 700px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    padding: 30px;
}

.card-title {
    text-align: center;
    color: #1a73e8;
    /* 使用蓝色强调教师主题 */
    margin-bottom: 25px;
    border-bottom: 2px solid #1a73e8;
    padding-bottom: 10px;
}

/* --- 信息网格布局 --- */
.info-grid {
    display: grid;
    grid-template-columns: 120px 1fr;
    gap: 1px;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    overflow: hidden;
}

.grid-label,
.grid-value {
    padding: 12px 15px;
    font-size: 15px;
    border-bottom: 1px solid #f0f0f0;
}

.grid-label {
    background-color: #f7f9fc;
    color: #666;
    font-weight: bold;
    text-align: right;
    /* 确保标签不会被长内容压缩 */
    white-space: nowrap;
}

.grid-value {
    background-color: white;
    color: #333;
    text-align: left;
    white-space: nowrap;
    /* 默认不换行 */
    overflow: hidden;
    text-overflow: ellipsis;
}

/* 🌟 特殊处理研究方向的长文本，允许换行 */
.grid-value.research-area {
    white-space: normal;
}


/* 移除最后一行的底部分隔线 */
.info-grid>div:nth-last-child(-n+2) {
    border-bottom: none;
}

/* --- 状态信息样式 --- */
.loading-message,
.error-message {
    padding: 15px;
    border-radius: 8px;
    text-align: center;
    margin-top: 20px;
    font-weight: bold;
}

.loading-message {
    background-color: #e8f0fe;
    color: #1a73e8;
    border: 1px solid #a8c7fa;
}

.error-message {
    background-color: #fcebeb;
    color: #ea4335;
    border: 1px solid #ea4335;
}

/* --- 底部操作区 (保留，尽管未在模板中使用) --- */
.card-footer {
    margin-top: 30px;
    text-align: center;
}

.btn-primary,
.btn-secondary {
    padding: 10px 20px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 16px;
    margin: 0 10px;
    transition: background-color 0.3s, opacity 0.3s;
}

.btn-primary {
    background-color: #1a73e8;
    color: white;
}

.btn-primary:hover {
    background-color: #0b50b5;
}

.btn-secondary {
    background-color: #f0f0f0;
    color: #333;
    border: 1px solid #ccc;
}

.btn-secondary:hover {
    background-color: #e0e0e0;
}
</style>