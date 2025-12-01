<template>
    <div class="login-container">
        <form @submit.prevent="loginStudent" class="login-form">
            <h2>学生登录</h2>

            <div class="form-group">
                <label for="username">学号:</label>
                <input type="text" id="username" v-model="username" required placeholder="请输入学号" />
            </div>

            <div class="form-group">
                <label for="password">密码:</label>
                <input type="password" id="password" v-model="password" required placeholder="请输入密码" />
            </div>

            <p v-if="errorMessage" class="error-message shake">{{ errorMessage }}</p>

            <button type="submit" :disabled="isLoggingIn">
                {{ isLoggingIn ? '登录中...' : '登 录' }}
            </button>

            <router-link to="/loginTeacher" class="loginType">切换到老师登录 »</router-link>

            <p v-if="successMessage" class="success-message">{{ successMessage }}</p>
        </form>
    </div>
</template>

<script setup>
import { useRouter } from 'vue-router';
import { ref } from 'vue';
import { login } from '@/api/authLogin.js';
import { useAuthStore } from '@/stores/authStore'

// --- 响应式数据 ---
const username = ref('');
const password = ref('');
const errorMessage = ref('');
const successMessage = ref('');
const isLoggingIn = ref(false);
const router = useRouter()

// --- 登录逻辑 ---
const loginStudent = async () => {
    errorMessage.value = '';
    successMessage.value = '';
    isLoggingIn.value = true;

    try {
        // 直接调用导入的 API 函数
        const responseData = await login(username.value, password.value);

        // 登录成功
        successMessage.value = '登录成功！正在跳转...';

        const role = responseData.roleCode;

        if (role === 0) {
            router.push('/homeStudent');
            const authStore = useAuthStore();
            authStore.setId(username.value);
        }

    } catch (error) {
        // 捕获登录失败
        console.error('登录错误:', error);

        if (error.roleCode === 1) {
            // 特殊处理 roleCode=1 导致的业务失败
            errorMessage.value = error.message;
        } else {
            // 处理 HTTP 错误或意外错误
            errorMessage.value = error.message || '登录失败，请检查网络或凭证。';
        }
    } finally {
        isLoggingIn.value = false; // 无论成功失败，结束加载状态
    }
};

</script>

<style scoped>
/* 定义登录表单的入场动画 */
@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* 定义错误信息的抖动动画 */
@keyframes shake {

    10%,
    90% {
        transform: translate3d(-1px, 0, 0);
    }

    20%,
    80% {
        transform: translate3d(2px, 0, 0);
    }

    30%,
    50%,
    70% {
        transform: translate3d(-4px, 0, 0);
    }

    40%,
    60% {
        transform: translate3d(4px, 0, 0);
    }
}

/* --- 样式修正与增强 --- */

.login-container {
    display: flex;
    justify-content: center;
    align-items: center;
    /* 修正背景图路径到 /loginBackground.jpg (public 目录下的绝对路径) */
    background-image: url("../assets/loginBackground.jpg");
    background-size: cover;
    /* 确保背景图片覆盖整个容器 */
    background-position: center;
    /* 确保背景图片居中 */
    background-repeat: no-repeat;

    /* 确保容器占据整个视口 */
    width: 100vw;
    height: 100vh;
    min-height: 100vh;

    /* 添加半透明遮罩，使表单更突出 */
    background-color: rgba(0, 0, 0, 0.2);

    font-family: 'Arial', sans-serif;
}

.login-form {
    background: rgba(255, 255, 255, 0.95);
    /* 表单使用半透明白色背景 */
    padding: 40px;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    /* 增强阴影效果 */
    width: 100%;
    max-width: 380px;

    /* 应用入场动画 */
    animation: fadeIn 0.8s ease-out;
}

h2 {
    text-align: center;
    margin-bottom: 30px;
    color: #333;
    /* 添加一个简单的过渡，让 H2 更有生命力 */
    transition: color 0.3s;
}

.form-group {
    margin-bottom: 20px;
}

label {
    display: block;
    margin-bottom: 8px;
    font-weight: bold;
    color: #555;
}

input[type="text"],
input[type="password"] {
    width: 100%;
    padding: 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    box-sizing: border-box;
    transition: border-color 0.3s, box-shadow 0.3s;
    /* 增加 box-shadow 过渡 */
}

input:focus {
    border-color: #007bff;
    box-shadow: 0 0 8px rgba(0, 123, 255, 0.2);
    /* 聚焦时添加光晕效果 */
    outline: none;
}

button {
    width: 100%;
    padding: 12px;
    background-color: #007bff;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 16px;
    transition: background-color 0.3s, transform 0.1s, box-shadow 0.3s;
    margin-bottom: 15px;
    /* 添加底部边距 */
}

button:hover:not(:disabled) {
    background-color: #0056b3;
    transform: translateY(-2px);
    /* 悬停时轻微上浮 */
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

button:active:not(:disabled) {
    transform: translateY(0);
    /* 点击时按下效果 */
}

button:disabled {
    background-color: #a0c3e8;
    cursor: not-allowed;
}

.loginType {
    display: block;
    /* 改为块级元素以便控制居中和间距 */
    text-align: center;
    color: #007bff;
    text-decoration: none;
    font-size: 0.9em;
    margin-top: 10px;
    transition: color 0.3s;
}

.loginType:hover {
    color: #0056b3;
    text-decoration: underline;
}

.error-message {
    color: #dc3545;
    background-color: #f8d7da;
    border: 1px solid #f5c6cb;
    padding: 10px;
    border-radius: 5px;
    margin-bottom: 15px;
    /* 改为 margin-bottom */
    margin-top: 0;
    text-align: center;
}

/* 应用抖动动画 */
.error-message.shake {
    animation: shake 0.5s;
}

.success-message {
    color: #28a745;
    background-color: #d4edda;
    border: 1px solid #c3e6cb;
    padding: 10px;
    border-radius: 5px;
    margin-top: 15px;
    text-align: center;
}
</style>