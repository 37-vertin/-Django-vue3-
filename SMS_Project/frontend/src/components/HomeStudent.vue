<template>
    <div class="home">

        <div class="main-layout">

            <NavigationStudent class="sidebar" />

            <div class="content">
                <RouterView  />
            </div>
        </div>
    </div>
</template>

<script setup lang="ts" name='Home'>
import NavigationStudent from './NavigationStudent.vue';


</script>

<style scoped>
.home {
    /* 容器占据视口全高 */
    min-height: 100vh;
    width: 100%;

    /* 🚨 关键修改：由于没有顶栏，直接让 .home 成为水平 flex 容器 */
    display: flex;
    flex-direction: row;
    /* 确保内容和侧边栏水平排列 */
}

/* 移除 .main-layout 的 flex: 1，因为它现在就是 .home 的子元素，
   并且我们直接将 .home 设置为 row flex 容器 */
.main-layout {
    display: flex;
    flex: 1;
    /* 确保它横向占据所有可用空间 */
    /* 由于 .home 是 flex-direction: row，.main-layout 内部元素会水平排列 */
}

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



/* 内容区域 (RouterView 的父容器) */
.content {
    flex: 1;
    /* 占据所有剩余水平空间 */

    /* 🚨 关键：允许内容区域滚动 */
    overflow-y: auto;

    /* 确保内容高度也是 100vh，以便内部内容可以滚动 */
    height: 100vh;

    padding: 20px;
    background-color: #f5f5f5;
    box-sizing: border-box;
}
</style>