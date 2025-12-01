# main_app/auth_backends.py

from django.contrib.auth.backends import BaseBackend
from .models import Students, Teachers, SuperTeachers

class MultiRolePlainTextBackend(BaseBackend):
    """
    自定义多角色认证后端，支持学生、教师、超级教师的明文密码认证
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        尝试使用提供的用户名和密码从多个模型中认证用户
        """
        if not username or not password:
            print("❌ DEBUG BACKEND: 用户名或密码为空")
            return None
        
        print(f"\n🔍 DEBUG BACKEND: 开始认证流程，用户名: {username}")
        
        # 1. 尝试学生登录
        try:
            student = Students.objects.get(student_id=username)
            print(f"✅ DEBUG BACKEND: 找到学生 ID: {student.student_id}")
            print(f"   DB 密码: {student.password}")
            print(f"   输入密码: {password}")
            
            if student.password == password:
                print(f"✅ DEBUG BACKEND: 学生密码验证成功")
                return student
            else:
                print(f"❌ DEBUG BACKEND: 学生密码验证失败")
        except Students.DoesNotExist:
            print(f"ℹ️  DEBUG BACKEND: 学生 ID {username} 未找到")
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND: 查询学生出错: {e}")
        
        # 2. 尝试普通教师登录
        try:
            teacher = Teachers.objects.get(teacher_id=username)
            print(f"✅ DEBUG BACKEND: 找到教师 ID: {teacher.teacher_id}")
            print(f"   DB 密码: {teacher.password}")
            
            if teacher.password == password:
                print(f"✅ DEBUG BACKEND: 教师密码验证成功")
                return teacher
            else:
                print(f"❌ DEBUG BACKEND: 教师密码验证失败")
        except Teachers.DoesNotExist:
            print(f"ℹ️  DEBUG BACKEND: 教师 ID {username} 未找到")
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND: 查询教师出错: {e}")
        
        # 3. 尝试超级教师登录
        try:
            super_teacher = SuperTeachers.objects.get(super_teacher_id=username)
            print(f"✅ DEBUG BACKEND: 找到超级教师 ID: {super_teacher.super_teacher_id}")
            print(f"   DB 密码: {super_teacher.password}")
            
            if super_teacher.password == password:
                print(f"✅ DEBUG BACKEND: 超级教师密码验证成功")
                return super_teacher
            else:
                print(f"❌ DEBUG BACKEND: 超级教师密码验证失败")
        except SuperTeachers.DoesNotExist:
            print(f"ℹ️  DEBUG BACKEND: 超级教师 ID {username} 未找到")
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND: 查询超级教师出错: {e}")
        
        print(f"❌ DEBUG BACKEND: 认证失败，所有模型都未找到匹配的用户\n")
        return None
    
    def get_user(self, user_id):
        """
        根据用户 ID 从任何模型中加载用户对象
        """
        print(f"\n🔍 DEBUG BACKEND get_user: 尝试加载用户 ID {user_id}")
        
        # 1. 尝试 SuperTeachers 模型（最高优先级）
        try:
            user = SuperTeachers.objects.get(pk=user_id)
            print(f"✅ DEBUG BACKEND get_user: 从 SuperTeachers 加载用户: {user.super_teacher_id}")
            return user
        except SuperTeachers.DoesNotExist:
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND get_user: SuperTeachers 查询出错: {e}")
        
        # 2. 尝试 Teachers 模型
        try:
            user = Teachers.objects.get(pk=user_id)
            print(f"✅ DEBUG BACKEND get_user: 从 Teachers 加载用户: {user.teacher_id}")
            return user
        except Teachers.DoesNotExist:
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND get_user: Teachers 查询出错: {e}")
        
        # 3. 尝试 Students 模型
        try:
            user = Students.objects.get(pk=user_id)
            print(f"✅ DEBUG BACKEND get_user: 从 Students 加载用户: {user.student_id}")
            return user
        except Students.DoesNotExist:
            pass
        except Exception as e:
            print(f"❌ DEBUG BACKEND get_user: Students 查询出错: {e}")
        
        print(f"❌ DEBUG BACKEND get_user: 找不到用户 ID {user_id}\n")
        return None