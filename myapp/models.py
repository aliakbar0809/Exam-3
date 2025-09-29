from django.db import models


class User(models.Model):

    username = models.CharField(max_length=100,unique=True)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.username
    

class Project(models.Model):

    title = models.CharField(max_length=100)
    description = models.CharField(max_length=150)
    owner = models.ForeignKey(User,on_delete=models.CASCADE)
    update_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.title


class Task(models.Model):

    project = models.ForeignKey(Project,on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=150)
    priority = models.IntegerField()
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateField(auto_now_add=True)

    def delete(self):
        self.is_deleted = True
        self.save(update_fields=['is_deleted'])

    def restore(self):
        self.is_deleted=False
        self.save(update_fields=['is_deleted'])

    def __str__(self):
        return self.title
