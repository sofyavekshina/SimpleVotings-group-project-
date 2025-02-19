from django.shortcuts import render
from django.http import HttpRequest
from django.core.exceptions import PermissionDenied
from .models import ReportModel

# Create your views here.
def admin_panel(request: HttpRequest):
    if not request.user.is_superuser:
        raise PermissionDenied()
    if request.method == "POST":
        ReportModel.objects.filter(reporter=request.POST.get("reporter"),reported_user=request.POST.get("reported_user")).delete()
    return render(request,"admin.html",{"reports":ReportModel.objects.all()})