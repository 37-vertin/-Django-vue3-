# main_app/permissions.py

from rest_framework import permissions
from main_app.models import SuperTeachers,Teachers 
# 确保导入了 SuperTeachers
def find_teacher_by_id(identifier):
    """查找 Teachers 实例。"""
    if identifier and identifier.upper().startswith('T'): # 假设普通教师ID以 'T' 开头
        try:
            return Teachers.objects.get(pk=identifier) 
        except Teachers.DoesNotExist:
            return None
    return None

class IsTeacherNoAuth(permissions.BasePermission):
    """
    针对普通教师的权限类，可以从 URL 参数或 POST/PUT 请求体中查找 teacherId。
    """
    def has_permission(self, request, view):
        
        # 1. 优先从 POST/PUT/PATCH 请求体中获取 ID
        teacher_id = request.data.get('teacherId') 
        
        # 2. 如果请求体中没有 (例如 GET 请求)，尝试从 URL 查询参数中获取 ID
        if not teacher_id:
            teacher_id = request.query_params.get('teacherId') 
        
        if not teacher_id:
            # 既没有在 body 中，也没有在 URL 中，权限失败
            return False

        # 3. 手动查找用户对象
        user = find_teacher_by_id(teacher_id)
        is_teacher = isinstance(user, Teachers)

        if is_teacher:
            # 核心修正：手动将找到的用户对象设置给 request.user
            request.user = user 
            return True
        
        # 未找到有效教师实例
        return False
# 辅助函数：根据 ID 查找用户（保持不变）
def find_super_teacher_by_id(identifier):
    """仅查找 SuperTeachers 实例，用于极简权限检查。"""
    if identifier and identifier.upper().startswith('ST'):
        try:
            # 字段名修正：SuperTeachers 的主键是 super_teacher_id
            # 确认 SuperTeachers.objects.get(pk=identifier) 是否能工作
            # 如果不能，则使用 SuperTeachers.objects.get(super_teacher_id=identifier)
            return SuperTeachers.objects.get(pk=identifier) 
        except SuperTeachers.DoesNotExist:
            return None
    return None

class IsSuperTeacherNoAuth(permissions.BasePermission):
    """
    🚨 警告：此权限类不依赖任何认证机制，直接通过 URL 参数判断身份。
    通过将有效用户实例赋值给 request.user 来阻止 Session 认证的默认行为。
    """
    def has_permission(self, request, view):
        # 1. 从 URL 查询参数中获取 ID
        teacher_id = request.query_params.get('teacherId')
        
        # 2. 手动查找用户对象
        user = find_super_teacher_by_id(teacher_id)
        
        # 3. 检查是否成功找到 SuperTeachers 实例
        is_super_teacher = isinstance(user, SuperTeachers)
        
        print(f"DEBUG NO_AUTH: Checking teacherId from URL: {teacher_id}")
        print(f"DEBUG NO_AUTH: Is SuperTeacher? {is_super_teacher}")
        
        if is_super_teacher:
            # 🚨 核心修正：手动将找到的用户对象设置给 request.user
            # 这会告诉 DRF/Django：“用户已认证，无需再进行 Session 检查。”
            request.user = user 
            return True
        
        # 如果不是超级教师，则返回 False
        return False