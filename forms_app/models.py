from django.db import models
from django.contrib.auth.models import User as DjangoUser

# Create your models here.

class ReportModel(models.Model):
    """Жалобы"""
    reporter = models.ForeignKey(DjangoUser, on_delete=models.CASCADE)
    reported_user = models.ForeignKey(DjangoUser, on_delete=models.CASCADE)
    description: models.CharField = models.CharField()
    time: models.DateTimeField = models.DateTimeField()

    def __str__(self):
        return "Жалоба на "+self.reported_user.get_username()