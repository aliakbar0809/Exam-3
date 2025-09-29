from rest_framework import serializers
from .models import *


class UserSerialize(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = '__all__'




class TaskSerialize(serializers.ModelSerializer):

    priority = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Task
        fields = '__all__'

    def validate(self, data):
        project = data.get('project')
        title = data.get('title')

        if Task.objects.filter(project=project, title=title, is_deleted=False).exists():
            raise serializers.ValidationError("Такая задача уже есть в этом проекте")
        
        return data
    
    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['status'] = "Удалена" if instance.is_deleted else "Активна"
        return rep
    



class ProjectSerializer(serializers.ModelSerializer):
    tasks = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = ['id', 'title', 'description', 'update_at','tasks']


    def get_tasks(self, obj):
        tasks = obj.task_set.filter(is_deleted=False)
        return TaskSerialize(tasks, many=True).data


    def validate_title(self, value):
        owner = self.context.get('owner')
        if owner and Project.objects.filter(owner=owner, title=value).exists():
            raise serializers.ValidationError("Проект с таким названием уже существует")
        return value


