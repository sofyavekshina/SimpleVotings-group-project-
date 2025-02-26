"""
URL configuration for forms_site project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
#from django.contrib import admin
from django.contrib import admin
from django.urls import path
from forms_app.views import profile_view, to_vote, base, success
from forms_app.views import login_page, register_page, forgot_pass, pass_reset_confirm, editing
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', base),
    path('voting/<str:code>', to_vote, name='voting'),
    path('success', success),
    path('admin/', admin.site.urls),
    path('login/', login_page, name='login_page'),
    path('accounts/login/', login_page, name='login_page'),
    path('logout/', login_page, name='login_page'),
    path('register/', register_page, name='register'),
    path('forgot_pass/', forgot_pass, name="forgot_pass"),
    path("reset/<uidb64>/<token>/", pass_reset_confirm, name="pass_reset_confirm"),
    path('profile/', profile_view, name="profile"),
    path("editing/", editing)    
]

