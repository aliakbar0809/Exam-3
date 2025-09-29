from django.urls import path
from .views import *

urlpatterns = [
    path('register/',register),
    path('login/', login),
    path('logout/', logout),


    path('projects/', list_projects),
    path('projects_create/', create_project),
    path('projects/<int:pk>/', project_detail),

    path('tasks/', tasks_list),
    path('tasks_create/', create_task),
    path('tasks/<int:pk>/', task_detail),
]
