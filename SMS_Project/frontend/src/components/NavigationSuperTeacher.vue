<template>
    <div class="menu">
        <div v-for="menu in menuData" :key="menu.name" class="menu-item" :class="{ expanded: menu.expanded }"
            @click="toggleMenu(menu)">
            <div class="menu-header" :class="{ active: menu.active }">
                {{ menu.name }}
            </div>

            <ul v-if="menu.children && menu.expanded" class="submenu">
                <li v-for="item in menu.children" :key="item.name" class="submenu-item" :class="{ active: item.active }"
                    @click.stop="selectSubmenu(menu, item)">
                    {{ item.name }}
                </li>
            </ul>
        </div>
    </div>
</template>

<script setup>
import { reactive } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const menuData = reactive([
    {
        name: '课程',
        path: '/homeSuperTeacher',
        expanded: true,
        active: true,
        children: [
            // 所有未实现的菜单项，暂时指向已实现的路径
            { name: '各科老师课程查询', path: '/homeSuperTeacher/teacherCourseQuerySuperTeacher', active: false },
            { name: '课程成绩查询', path: '/homeSuperTeacher/courseStudentScoresSuperTeacher', active: true },
            { name: '权限赋予', path: '/homeSuperTeacher/grantScoreModificationPermissionSuperTeacher', active: false },
        ]
    },
    {
        name: '个人信息',
        // 父菜单点击时，直接跳转到父路径，默认重定向会生效
        path: '/homeSuperTeacher',
        expanded: true,
        active: true,
        children: [
            // 子菜单路径
            { name: '个人信息查询', path: '/homeSuperTeacher/identifySuperTeacher', active: false }
        ]
    }
]);

const toggleMenu = (selectedMenu) => {
    // 保持展开/收缩逻辑不变
    selectedMenu.expanded = !selectedMenu.expanded;

    menuData.forEach(menu => {
        if (menu !== selectedMenu) {
            menu.expanded = false;
        }
    });

    // 保持激活状态逻辑不变
    menuData.forEach(menu => menu.active = (menu === selectedMenu));

};

const selectSubmenu = (parentMenu, selectedItem) => {
    // 清除所有激活状态的逻辑不变
    menuData.forEach(menu => {
        menu.active = false;
        if (menu.children) {
            menu.children.forEach(item => item.active = false);
        }
    });

    parentMenu.active = true;
    selectedItem.active = true;
    if (selectedItem.path) {
        router.push(selectedItem.path);
    }
};
</script>

<style scoped>
/* ------------------------------------------- */
/* 蓝色背景，黑色字体主题 */
/* ------------------------------------------- */

/* 定义颜色变量 */
:root {
    /* 文本颜色改为黑色/深灰色 */
    --text-primary: #111111;
    /* 主要文字颜色 (深黑) */
    --text-secondary: #333333;
    /* 次要文字颜色 (深灰) */

    /* 背景颜色：使用更饱和的蓝色 */
    --main-bg-color: #2c7be5;
    /* 主菜单背景色 (中蓝色) */
    --submenu-bg: #4c8be5;
    /* 子菜单背景色 (略深的蓝色) */

    /* 悬停和选中时的背景和高亮，使用白色/亮色 */
    --hover-bg: rgba(255, 255, 255, 0.15);
    /* 悬停时的半透明白色叠加 */
    --active-bg: rgba(255, 255, 255, 0.3);
    /* 选中时的半透明白色叠加 */
    --active-accent: #ffffff;
    /* 选中强调色 (白色) */
    --border-color: rgba(255, 255, 255, 0.2);
    /* 分隔线颜色 (半透明白色) */
}

.menu {
    width: 205px;
    /* ************** 关键修改点 ************** */
    /* 导航栏背景改为强蓝色，并使用 !important 增强优先级 (如果需要) */
    background-color: var(--main-bg-color) !important;
    /* *************************************** */

    color: var(--active-accent);
    /* 默认文字颜色改为白色 */
    font-family: sans-serif;
    height: 100vh;
    box-shadow: 3px 0 10px rgba(0, 0, 0, 0.4);
    overflow-y: auto;
}

.menu-item {
    cursor: pointer;
    user-select: none;
    border-bottom: 1px solid var(--border-color);
    color: var(--active-accent);
    /* 菜单项文字颜色 (白色) */
}

/* 菜单头部样式 */
.menu-header {
    padding: 15px 20px;
    font-size: 16px;
    font-weight: bold;
    display: flex;
    align-items: center;
    background-color: transparent;
    transition: background-color 0.2s, font-size 0.2s;
}

/* 菜单头选中/高亮状态 */
.menu-header.active {
    font-size: 17px;
    background-color: var(--active-bg);
    /* 选中背景色 (半透明白) */
    color: var(--active-accent);
}

.menu-header:hover {
    background-color: var(--hover-bg);
    /* 悬停背景色 (半透明白) */
    color: var(--active-accent);
}

/* 子菜单容器 */
.submenu {
    list-style: none;
    padding: 0;
    margin: 0;
    /* 子菜单背景色：略深的蓝色 */
    background-color: var(--submenu-bg);
    overflow: hidden;
}

/* 子菜单项样式 */
.submenu-item {
    padding: 12px 20px 12px 40px;
    font-size: 14px;
    color: var(--active-accent);
    /* 子菜单项文字颜色 (白色) */
    border-bottom: 1px solid var(--border-color);
    transition: background-color 0.2s, font-size 0.2s;
}

.submenu-item:hover {
    background-color: var(--hover-bg);
    color: var(--active-accent);
}

/* 子菜单项选中/高亮状态 */
.submenu-item.active {
    font-size: 15.5px;
    color: var(--active-accent);
    background-color: var(--active-bg);
    font-weight: bold;
    border-left: 4px solid var(--active-accent);
    /* 左侧加白色高亮条 */
    padding-left: 36px;
}
</style>