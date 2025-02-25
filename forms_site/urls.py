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
from django.contrib import admin
from django.urls import path
from forms_app.views import *
from forms_app.save_vote import export_to_excel

urlpatterns = [
    path("results/<str:code>/sections/general/", results_general_section),
    path("results/<str:code>/sections/graphics/", results_graphics_section),
    path("results/<str:code>/sections/separate/", results_separate_section),
    path("results/<str:code>/", results_page),
    path("results/<str:form_id>/save/", export_to_excel),
]