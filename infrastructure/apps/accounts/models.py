from django.db import models
import uuid

# Create your models here.
class ORMUser(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    
    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email