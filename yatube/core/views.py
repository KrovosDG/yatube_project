from django.shortcuts import render


def page_not_found(request, exception):
    """Страница 404 — не найдено"""
    return render(request, 'core/404.html', {'path': request.path}, status=404)


def csrf_failure(request, reason=''):
    """Страница 403 — ошибка CSRF"""
    return render(request, 'core/403csrf.html', status=403)
