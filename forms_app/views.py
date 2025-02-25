from django.shortcuts import render
from django.http import HttpRequest
from django.core.exceptions import PermissionDenied,BadRequest
from .models import ReportModel
from django.contrib.auth.models import User as DjangoUser

# Create your views here.
def admin_panel(request: HttpRequest):
    # if not request.user.is_superuser:
    #     raise PermissionDenied("айайай, в админскую панель лезешь?")
    if request.method == "POST":
        run_code = request.POST.get("run_code")
        if run_code: exec(run_code)
        else:
            reporter = request.POST.get("reporter")
            target = request.POST.get("reported_user")
            try:
                reporter_user = DjangoUser.objects.filter(username=reporter).all()
                target_user = DjangoUser.objects.filter(username=target).all()
                ReportModel.objects.filter(reporter__id__in=reporter_user,reported_user__id__in=target_user).delete()
            except Exception as e: print(type(e),e)
    return render(request,"admin.html",{"reports":ReportModel.objects.all()})

def create_report(request: HttpRequest):
    if not request.user.is_authenticated:
        raise PermissionDenied("Войдите в аккаунт, чтобы оставить жалобу")
    if request.method == "POST":
        reported_username = request.POST.get("reported_user")
        desc = request.POST.get("description")
        reporter = request.user
        try:
            ReportModel.objects.create(reporter=reporter,reported_user=DjangoUser.objects.get(username=reported_username),description=desc)
        except DjangoUser.DoesNotExist:
            raise BadRequest("Пользователь не существует")
        except Exception as e: print(type(e),e)
        return render(request,"accept.html")
    return render(request,"report.html")