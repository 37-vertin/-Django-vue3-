import { createRouter, createWebHistory } from 'vue-router'
import LoginStudent from '@/components/LoginStudent.vue'
import LoginTeacher from '@/components/LoginTeacher.vue'
import NavigationStudent from '@/components/NavigationStudent.vue'
import NavigationTeacher from '@/components/NavigationTeacher.vue'
import IdentifySuperTeacher from '@/components/IdentifySuperTeacher.vue'
import NavigationSuperTeacher from '@/components/NavigationSuperTeacher.vue'
import HomeSuperTeacher from '@/components/HomeSuperTeacher.vue'
import HomeStudent from '@/components/HomeStudent.vue'
import IdentifyStudent from '@/components/IdentifyStudent.vue'
import CourseQueryStudent from '@/components/CourseQueryStudent.vue'
import CourseScoreStudent from '@/components/CourseScoreStudent.vue'
import TeacherCourseQuerySuperTeacher from '@/components/TeacherCourseQuerySuperTeacher.vue'
import CourseStudentScoresSuperTeacher from '@/components/CourseStudentScoresSuperTeacher.vue'
import GrantScoreModificationPermissionSuperTeacher from '@/components/GrantScoreModificationPermissionSuperTeacher.vue'
import HomeTeacher from '@/components/HomeTeacher.vue'
import TeacherCourseManagement from '@/components/TeacherCourseManagement.vue'
import TeacherScoreOverride from '@/components/TeacherScoreOverride.vue'
import IdentifyTeacher from '@/components/IdentifyTeacher.vue'

const routes = [
  { path: '/', redirect: '/loginStudent' }, // 默认跳转到登录页面
  { path: '/loginStudent', component: LoginStudent }, // 登录页面
  { path: '/loginTeacher', component: LoginTeacher },
  { path: '/navigationStudent', component: NavigationStudent },
  { path: '/navigationTeacher', component: NavigationTeacher },
  { path: '/navigationSuperTeacher', component: NavigationSuperTeacher },

  {
    path: '/homeSuperTeacher',
    component: HomeSuperTeacher,
    children: [
      { path: 'identifySuperTeacher', component: IdentifySuperTeacher },
      { path: 'teacherCourseQuerySuperTeacher', component: TeacherCourseQuerySuperTeacher },
      { path: 'CourseStudentScoresSuperTeacher', component: CourseStudentScoresSuperTeacher },
      { path: 'grantScoreModificationPermissionSuperTeacher', component: GrantScoreModificationPermissionSuperTeacher },
      
    ],
  },

  {
    path: '/homeStudent',
    component: HomeStudent,
    children: [
      { path: 'identifyStudent', component: IdentifyStudent },
      { path: 'query', component: CourseQueryStudent }, 
      { path: 'score', component: CourseScoreStudent }, 
    ]
  },

  {
    path: '/homeTeacher',
    component: HomeTeacher,
    children: [
      { path: 'teacherCourseManagement', component: TeacherCourseManagement },
      { path: 'teacherScoreOverride', component: TeacherScoreOverride },
      { path: 'identifyTeacher', component: IdentifyTeacher },
      
      
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router