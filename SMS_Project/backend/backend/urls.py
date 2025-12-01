# <项目名称>/urls.py

from django.urls import path, include

urlpatterns = [
    # ...
    # 匹配 /api/
    path('api/', include('main_app.urls')), 
]