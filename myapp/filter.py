


def project_filter(queryset, params):
    title = params.get('title')
    if title:
        queryset = queryset.filter(title__icontains=title)
    return queryset



def task_filter(queryset, params):
    priority = params.get('priority')
    title = params.get('title_task')
    
    if priority:
        priority = priority
        queryset = queryset.filter(priority=priority)
    
    if title:
        queryset = queryset.filter(title__icontains=title)
    
    return queryset
