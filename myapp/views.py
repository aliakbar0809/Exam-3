from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import User, Project, Task
from .serializers import ProjectSerializer, TaskSerialize, UserSerialize
from .filter import project_filter, task_filter
from .paginator import TaskProjectPagination


@api_view(['POST'])
def register(request):
    serializer = UserSerialize(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    try:
        user = User.objects.get(username=username, password=password)
        request.session['user_id'] = user.id
        return Response({"message": "Вы вошли"}, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({"message": "Неверный логин или пароль"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout(request):
    if request.session.get('user_id'):
        request.session.flush()  
        return Response({"message": "Вы вышли из системы"}, status=status.HTTP_200_OK)
    return Response({"message": "Вы не были авторизованы"}, status=status.HTTP_400_BAD_REQUEST)


# CRUD PROJECT 

@api_view(['POST'])
def create_project(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    user = User.objects.get(id=user_id)

    serializer = ProjectSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(owner=user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def list_projects(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    user = User.objects.get(id=user_id)
    projects = Project.objects.filter(owner=user)
    projects = project_filter(projects, request.query_params)

    paginator = TaskProjectPagination()
    page = paginator.paginate_queryset(projects, request)
    serializer = ProjectSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET', 'PUT', 'DELETE', 'POST'])
def project_detail(request, pk):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        project = Project.objects.get(pk=pk)
    except Project.DoesNotExist:
        return Response({"error": "Проект не найден"}, status=status.HTTP_404_NOT_FOUND)

    if project.owner.id != user_id:
        return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        serializer = ProjectSerializer(project)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = ProjectSerializer(project, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        project.delete()  
        return Response({"message": "Проект удалён"}, status=status.HTTP_200_OK)


# CRUD TASKS

@api_view(['POST'])
def create_task(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    project_id = request.data.get('project')
    if not project_id:
        return Response({"error": "Поле 'project' обязательно"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        project = Project.objects.get(id=project_id, owner_id=user_id)
    except Project.DoesNotExist:
        return Response({"error": "Проект не найден или вам не принадлежит"}, status=status.HTTP_404_NOT_FOUND)

    serializer = TaskSerialize(data=request.data)
    if serializer.is_valid():
        serializer.save(project=project)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def tasks_list(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    tasks = Task.objects.filter(project__owner_id=user_id, is_deleted=False)
    tasks = task_filter(tasks, request.query_params)

    paginator = TaskProjectPagination()
    page = paginator.paginate_queryset(tasks, request)
    serializer = TaskSerialize(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET', 'PUT', 'DELETE', 'POST'])
def task_detail(request, pk):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({"error": "Вы не авторизованы"}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return Response({"error": "Задача не найдена"}, status=status.HTTP_404_NOT_FOUND)

    if task.project.owner.id != user_id:
        return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        serializer = TaskSerialize(task)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = TaskSerialize(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        task.is_deleted = True
        task.save(update_fields=['is_deleted'])
        return Response({"message": "Задача удалена"}, status=status.HTTP_200_OK)

    if request.method == 'POST':
        task.restore()  
        return Response({"message": "Задача восстановлена"}, status=status.HTTP_200_OK)
