<template>
    <div class="app">
        <RouterView />
    </div>
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router';
</script>

<style>
/* 全局样式：放在不带scoped的style标签中，提高优先级 */
html,
body {
    width: 100%;
    height: 100%;
    margin: 0;
    padding: 0;
    /* 强制指定字体，覆盖Element Plus默认字体 */
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

/* 给项目根容器增加更高优先级的样式隔离 */
.app {
    width: 100%;
    height: 100%;
}

/* 重置Element Plus可能影响的基础元素样式 */
.app * {
    /* 继承根容器的字体设置 */
    font-family: inherit !important;
    /* 避免Element Plus默认的外边距影响 */
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}
</style>

<!-- 保留scoped样式用于组件内特殊样式（如果有） -->
<style scoped>
/* 这里可以放只作用于App.vue的局部样式 */
</style>
