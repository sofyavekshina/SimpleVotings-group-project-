from django.db import models
from django.contrib.auth.models import User as DjangoUser

# Create your models here.

class ReportModel(models.Model):
    """Жалобы"""
    reporter = models.ForeignKey(DjangoUser, on_delete=models.CASCADE,related_name="report_creator")
    reported_user = models.ForeignKey(DjangoUser, on_delete=models.CASCADE,related_name="report_target")
    description: models.CharField = models.CharField(max_length=500)
    time: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    class Meta:
        app_label = 'forms_app'
    def __str__(self):
        return "Жалоба на "+self.reported_user.get_username()