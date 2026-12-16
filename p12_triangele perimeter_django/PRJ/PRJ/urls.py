"""
URL configuration for PRJ project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
import WAPI.views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('calculate_triangle_perimeter/<int:lat1>/<int:lon1>/<int:lat2>/<int:lon2>/<int:lat3>/<int:lon3>/',WAPI.views.calculate_triangle_perimeter,name='triangle_perimeter')
]
