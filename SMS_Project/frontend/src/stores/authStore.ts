import { defineStore } from 'pinia';

/**
 * 认证状态接口定义 (TypeScript)
 */
interface AuthState {
    currentId: string | null;
    authToken: string | null; 
}

export const useAuthStore = defineStore('auth', {
    // 使用 AuthState 接口定义状态的类型
    state: (): AuthState => ({
        currentId: localStorage.getItem('Id') || null,      // 尝试从本地存储初始化学号
        authToken: localStorage.getItem('Token') || null,  // ✅ 新增：尝试从本地存储初始化 Token
    }),
    
    actions: {
        /**
         * 登录成功后设置学号和 Token
         * @param id 要设置的学号
         * @param token 要设置的认证 Token
         */
        setAuth(id: string, token: string) {
            this.currentId = id;
            this.authToken = token;
            
            // 最佳实践：将学号和 Token 存储到 localStorage
            localStorage.setItem('Id', id);
            localStorage.setItem('Token', token); // ✅ 新增：存储 Token
        },
        
        /**
         * 用于退出登录或清理状态
         */
        clearAuth() {
            this.currentId = null;
            this.authToken = null; // ✅ 清除 Token
            
            localStorage.removeItem('Id');
            localStorage.removeItem('Token'); // ✅ 清除本地存储的 Token
        },

        // 由于 setAuth 已经涵盖了登录逻辑，单独的 setId 和 initialize 变得冗余，但如果您需要，可以保持它们。
        // 为了兼容之前的代码，我们保留 setId，但建议使用 setAuth。
        setId(id: string) {
            this.currentId = id;
            localStorage.setItem('Id', id);
        },
        
        // 🌟 建议：如果您的 API 允许单独更新 Token，可以添加这个 action
        setToken(token: string) {
            this.authToken = token;
            localStorage.setItem('Token', token);
        }
    },

    getters: {
        /**
         * 获取当前学号
         */
        getId(state: AuthState): string | null {
            return state.currentId;
        },
        
        
        getToken(state: AuthState): string | null {
            return state.authToken;
        },
        
        /**
         * 检查是否已登录 (现在需要同时检查 id 和 token)
         */
        isLoggedIn(state: AuthState): boolean {
            return !!state.currentId && !!state.authToken; // 🌟 优化：同时要求 Id 和 Token
        },
    },
});