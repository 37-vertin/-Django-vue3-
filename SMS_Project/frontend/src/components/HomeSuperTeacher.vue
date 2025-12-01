<template>
    <div class="home">

        <div class="main-layout">

            <NavigationSuperTeacher class="sidebar" />

            <div class="content">
                <RouterView :superTeacherId="currentId" />
            </div>
        </div>
    </div>
</template>

<script setup lang="ts" name='Home'>
import NavigationSuperTeacher from './NavigationSuperTeacher.vue';
import { useAuthStore } from '@/stores/authStore';
import { storeToRefs } from 'pinia'
const authStore = useAuthStore();
const { currentId } = storeToRefs(authStore);
</script>

<style scoped>
.home {
    /* 保持垂直布局，因为可能上面还有顶栏 */
    display: flex;
    flex-direction: column;
    min-height: 100vh;
    width: 100%;
    /* ... 背景样式保持不变 ... */
}

/* 新增：主内容区域 (侧边栏 + RouterView) */
.main-layout {
    display: flex;
    /* 关键：改为水平布局 */
    flex: 1;
    /* 占据 .home 的所有剩余垂直空间 */
}

/* 侧边菜单样式 (如果 NavigationSuperTeacher 是侧边菜单) */
.sidebar {
    width: 205px;
    flex-shrink: 0;

    /* 1. 默认占满视口高度 (解决内容不足时的高度问题) */
    min-height: 100vh;

    /* 2. 移除 height: 100%; 或明确设置为 auto */
    /* 在 Flex 容器中，当 min-height 被设置后，如果内容超过 min-height，
       Flex 子项会自然拉伸到父容器的内容高度，达到随内容自动拉伸的效果。*/
    height: auto;

    /* 保持 NavigationTeacher 自身的样式 */
    overflow-y: auto;
}

.content {
    flex: 1;
    /* 关键：内容区域占据所有剩余水平空间 */
    padding: 20px;
    overflow-y: auto;
    /* 允许内容区域滚动 */
    /* ... 其他背景和边距样式 ... */
}
</style>