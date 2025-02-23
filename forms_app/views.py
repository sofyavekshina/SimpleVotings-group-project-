from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from forms_app.models import ComplaintModel, FormModel
import datetime

def complaints_page(request):
    data = ComplaintModel.objects.all()
    context = {"page_title":"Жалобы", "data":data}
    return render(request, "complaints.html", context)

def write_complaint_page(request):
    context = {"page_title":"Написание жалобы"}
    if request.method == "POST":
        complaint = request.POST.get("complaint", 0)
        form_id = request.POST.get("form_id", 0)
        form = FormModel(id=form_id)
        ComplaintModel(datetime=datetime.date.today(), form=form, text=complaint).save()
    return render(request, "write_complaint.html", context)
