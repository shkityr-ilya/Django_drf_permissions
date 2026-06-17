from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('api/', include('advertisements.urls')),  # указываем наш модуль
    path('admin/', admin.site.urls),
]