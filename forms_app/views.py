from django.shortcuts import render
from django.http import HttpRequest
from django.core.exceptions import PermissionDenied,BadRequest
from .models import ReportModel
from django.contrib.auth.models import User as DjangoUser

# Create your views here.
def admin_panel(request: HttpRequest):
    if not request.user.is_superuser:
        raise PermissionDenied("айайай, в админскую панель лезешь?")
    if request.method == "POST":
        ReportModel.objects.filter(reporter=request.POST.get("reporter"),reported_user=request.POST.get("reported_user")).delete()
        ReportModel.save()
    return render(request,"admin.html",{"reports":ReportModel.objects.all()})

def create_report(request: HttpRequest):
    if not request.user.is_authenticated:
        raise PermissionDenied("Войдите в аккаунт, чтобы оставить жалобу")
    if request.method == "POST":
        reported_username = request.POST.get("reported_user")
        reporter = request.user
        try:
            ReportModel.objects.create(reporter=reporter,reported_user=DjangoUser.objects.get(username=reported_username))
        except DjangoUser.DoesNotExist:
            raise BadRequest("Пользователь не существует")
        ReportModel.save()
    return render(request,"report.html",{"reports":ReportModel.objects.all()})