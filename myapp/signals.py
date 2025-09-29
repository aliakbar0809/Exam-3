from django.db.models.signals import pre_delete
from django.dispatch import receiver
from .models import Project

@receiver(pre_delete, sender=Project)
def soft_delete_tasks_on_project_delete(sender, instance, **kwargs):
    instance.task_set.update(is_deleted=True)
