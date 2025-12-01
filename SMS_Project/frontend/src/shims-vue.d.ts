// shims-vue.d.ts

// 声明所有以 .vue 结尾的文件，告诉 TypeScript 它们是一个 Vue 组件
declare module '*.vue' {
  import { DefineComponent } from 'vue'
  // 这里的 any, any, any 表示组件的 Props, Emits, Slots 的类型，我们使用通用的 any
  const component: DefineComponent<{}, {}, any>
  export default component
}
