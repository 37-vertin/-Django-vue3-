# main_app/urls.py

from django.urls import path, re_path 
from . import views 
from .views import (
    MultiLoginAPIView,
    StudentCourseListView,
    StudentInfoAPIView,
    StudentScoreAPIView, # 确保也导入了成绩查询视图
    TeacherCourseListAPIView, 
    SuperTeacherCourseListAPIView, # 🌟 必须导入这个新的类
    TeacherScoreUpdateAPIView,
    TeacherCourseStudentsAPIView,
    # 确保导入了函数视图 get_teacher_info_view
    get_teacher_info_view, 
    SuperTeacherAllCoursesAPIView,
    SuperTeacherInfoAPIView
)

urlpatterns = [
    # 认证和登录
    path('login/', MultiLoginAPIView.as_view(), name='api_multi_login'),
    
    # 学生相关视图
    path('student/courses/', StudentCourseListView.as_view(), name='student_courses_list'), 
    path('student/info/', StudentInfoAPIView.as_view(), name='student_info'),
    path('student/scores/', StudentScoreAPIView.as_view(), name='student_scores'), # 映射学生查成绩视图
    
    # 教师核心功能视图 (普通教师)
    
    # 1. 教师个人授课列表
    path('teacher/my-courses/', TeacherCourseListAPIView.as_view(), name='teacher_my_courses'), 
    
    # 2. 课程下的学生成绩列表
    path('teacher/course-students/', TeacherCourseStudentsAPIView.as_view(), name='teacher-course-students'),
    
    # 3. 成绩更新
    path('teacher/score/update/', TeacherScoreUpdateAPIView.as_view(), name='teacher-score-update'),
    
    # 教师信息视图 (基于函数)
    path('teacher/info/', get_teacher_info_view, name='teacher_info'),
    re_path(r'^teacher/info/(?P<employee_id>[A-Za-z0-9]+)/$', get_teacher_info_view, name='teacher_info_by_id'),
    
    # 🌟 超级教师/管理员视图 (新添加)
    #
    path('super/all-courses/', SuperTeacherAllCoursesAPIView.as_view(), name='super_all_courses'),
    
    path('super/info/', SuperTeacherInfoAPIView.as_view(), name='super_teacher_info'),
    # -----------------------------------------------------------
    path('super-teacher/all-teachers/', views.AllTeachersAPIView.as_view()),
    path('super-teacher/course-override-status/', views.CourseOverrideStatusAPIView.as_view()),
    path('super-teacher/check-permission/', views.CheckOverridePermissionAPIView.as_view()),
    path('super-teacher/grant-override/', views.grant_override_permission_api_view),
    path('super-teacher/revoke-override/', views.revoke_override_permission_api_view),
    path('teacher/score/override/update/', views.teacher_score_override_api_view),
]