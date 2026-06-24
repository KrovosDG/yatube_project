# Создание проекта — AutoGarage (автомобильный форум)

## Описание проекта

**AutoGarage** — форум для автолюбителей, где можно обсуждать ремонт, тюнинг и всё, что связано с автомобилями.

Пользователи могут создавать обсуждения, объединять их в тематические разделы и просматривать профили других участников.

**Автор проекта:** Absolut | [GitHub](https://github.com/KrovosDG) | [Telegram](https://t.me/marsh_dg)

---

## 1. Начало работы: настройка репозитория и окружения

### 1.1. Создание Git-репозитория

В начале создали Git-репозиторий для проекта:

- **Название репозитория**: `yatube_project`
- **Тип репозитория**: `Public`
- **Файл `.gitignore`** — перечислены файлы и папки, которые Git не отслеживает (`venv/`, `db.sqlite3`, `__pycache__/`)

### 1.2. Настройка терминала

Терминал `PowerShell` был заменён на `Git Bash` — вся работа осуществлялась через него.

### 1.3. Создание и активация виртуального окружения

Виртуальное окружение нужно для изолированной среды — зависимости проекта не конфликтуют с другими проектами на компьютере.

```bash
python -m venv venv
source venv/Scripts/activate  # для Windows в Git Bash
source venv/bin/activate      # для Linux/Mac
```

### 1.4. Установка Django

```bash
pip install django==4.2.29
```

### 1.5. Создание структуры проекта

```bash
django-admin startproject yatube
```

После выполнения команды появилась базовая структура с настройками проекта.

### 1.6. Запуск сайта в dev-режиме

```bash
python manage.py runserver
```

Django запускает встроенный сервер разработчика. Сайт доступен по адресу `http://127.0.0.1:8000/`. Остановить — `Ctrl+C`.

### 1.7. Создание requirements.txt

```bash
pip freeze > requirements.txt
```

Файл `requirements.txt` хранит список всех зависимостей. Это нужно, потому что папка `venv/` исключена из Git — другой разработчик установит все библиотеки командой:

```bash
pip install -r requirements.txt
```

### 1.8. Отправка проекта на GitHub

```bash
git add .
git commit -m 'Создание структуры проекта'
git push
```

---

## 2. Создание приложений

### 2.1. Создание приложения posts

```bash
python manage.py startapp posts
```

- `startapp` — команда создания шаблона приложения
- `posts` — название приложения

### 2.2. Структура приложения

При создании приложения Django создаёт базовый набор файлов:

- **`models.py`** — описание структуры базы данных
- **`views.py`** — обработчики запросов (получают запрос, возвращают ответ)
- **`urls.py`** — маршруты URL (какой адрес вызывает какую view-функцию)
- **`admin.py`** — настройки отображения в административной панели
- **`migrations/`** — история изменений базы данных
- **`tests/`** — тесты приложения

### 2.3. Регистрация приложения

В файле `settings.py` добавили приложение в список `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'posts.apps.PostsConfig',
    'users.apps.UsersConfig',
    'about.apps.AboutConfig',
    'core.apps.CoreConfig',
    'django.contrib.admin',
    'django.contrib.auth',
    # ...
]
```

---

## 3. Работа с URLs и Views

### 3.1. Принцип работы

Когда пользователь заходит по URL, Django ищет совпадение в списке `urlpatterns` и вызывает соответствующую view-функцию.

Функция `path()` связывает URL с обработчиком:
- **`route`** — шаблон адреса
- **`view`** — функция-обработчик

### 3.2. Настройка urls.py для проекта

**`yatube/urls.py`:**
```python
from django.contrib import admin
from django.urls import include, path
from core import views as core_views

handler404 = core_views.page_not_found
handler403 = core_views.csrf_failure

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('users.urls')),
    path('auth/', include('django.contrib.auth.urls')),
    path('about/', include('about.urls', namespace='about')),
    path('', include('posts.urls', namespace='posts')),
]
```

**Что здесь происходит:**
- `handler404` и `handler403` — подключаем кастомные страницы ошибок
- `include()` — передаёт обработку URL в файл другого приложения
- `namespace='posts'` — позволяет ссылаться на маршруты как `'posts:index'`

### 3.3. Маршруты приложения posts

**`posts/urls.py`:**
```python
app_name = 'posts'

urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.post_create, name='post_create'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    path('posts/<int:post_id>/edit/', views.post_edit, name='post_edit'),
    path('posts/<int:post_id>/delete/', views.post_delete, name='post_delete'),
    path('profile/search/', views.profile_search, name='profile_search'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('group/<slug:slug>/', views.group_posts, name='group_list'),
    path('groups/search/', views.group_search, name='group_search'),
    path('groups/', views.groups_list, name='groups_list'),
]
```

**Конвертеры пути:**
- `<int:post_id>` — захватывает целое число из URL (например, `/posts/5/` → `post_id=5`)
- `<str:username>` — захватывает строку (например, `/profile/Krovos_DG/` → `username='Krovos_DG'`)
- `<slug:slug>` — захватывает slug-строку (буквы, цифры, дефисы)

---

## 4. Работа с шаблонами (templates)

### 4.1. Организация шаблонов

Шаблоны хранятся в папке `templates/` в корне проекта. В `settings.py` указан путь к ним:

```python
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')

TEMPLATES = [{
    'DIRS': [TEMPLATES_DIR],
    'APP_DIRS': True,
    # ...
}]
```

### 4.2. Теги шаблонов

#### `{% extends %}` — наследование

```html
{% extends 'base.html' %}
```
Дочерний шаблон наследует всё из `base.html` и может переопределить блоки.

#### `{% block %}` — блоки контента

```html
{% block content %}
  Здесь будет контент страницы
{% endblock %}
```

#### `{% include %}` — вставка фрагментов

```html
{% include 'includes/header.html' %}
```
Повторяющиеся части (шапка, подвал, пагинация) хранятся в отдельных файлах.

### 4.3. Структура шаблонов AutoGarage

```
templates/
├── base.html                    # Базовый шаблон (Bootstrap, CSS)
├── includes/
│   ├── header.html              # Шапка сайта (навигация, поиск)
│   ├── footer.html              # Подвал сайта
│   └── paginator.html           # Постраничная навигация
├── posts/
│   ├── index.html               # Главная страница с лентой обсуждений
│   ├── group_list.html          # Страница раздела
│   ├── groups_list.html         # Список всех разделов
│   ├── post_detail.html         # Страница обсуждения
│   ├── post_form.html           # Форма создания/редактирования
│   ├── post_confirm_delete.html # Подтверждение удаления
│   ├── profile.html             # Профиль участника
│   └── profile_search.html      # Поиск участников
├── users/
│   ├── signup.html              # Регистрация
│   ├── login.html               # Вход
│   ├── confirm_sent.html        # "Письмо отправлено"
│   ├── confirm_success.html     # "Аккаунт активирован"
│   └── confirm_error.html       # Ошибка подтверждения
├── about/
│   ├── author.html              # Об авторе
│   └── tech.html                # Технологии
└── core/
    ├── 404.html                 # Страница "не найдено"
    └── 403csrf.html             # Страница ошибки CSRF
```

### 4.4. Передача данных через context

```python
def index(request):
    context = {
        'page_obj': page_obj,
        'total_posts': Post.objects.count(),
        'query': query,
    }
    return render(request, 'posts/index.html', context)
```

В шаблоне доступны все переменные из словаря `context`:
```html
<p>Всего обсуждений: {{ total_posts }}</p>
{% for post in page_obj %}
  <p>{{ post.text }}</p>
{% endfor %}
```

---

## 5. Работа с базами данных и моделями

### 5.1. Модели AutoGarage

**`posts/models.py`:**
```python
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Post(models.Model):
    text = models.TextField(verbose_name='Текст обсуждения')
    pub_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата публикации')
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Автор'
    )
    group = models.ForeignKey(
        'Group',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='posts',
        verbose_name='Раздел'
    )

    def __str__(self):
        return self.text[:50]

    class Meta:
        verbose_name = 'Обсуждение'
        verbose_name_plural = 'Обсуждения'
        ordering = ['-pub_date']  # Сортировка: новые сверху


class Group(models.Model):
    title = models.CharField(max_length=200, verbose_name='Название раздела')
    slug = models.SlugField(unique=True, verbose_name='Slug')
    description = models.TextField(verbose_name='Описание')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Раздел'
        verbose_name_plural = 'Разделы'
```

**Что здесь происходит:**
- `verbose_name` — человекочитаемое название поля, отображается в админке
- `Meta.ordering` — автоматическая сортировка при получении из БД
- `auto_now_add=True` — дата устанавливается автоматически при создании
- `on_delete=models.CASCADE` — если автор удалён, удаляются и его обсуждения
- `blank=True, null=True` — поле `group` необязательное (обсуждение может быть без раздела)
- `related_name='posts'` — обратная связь: `user.posts.all()` и `group.posts.all()`

### 5.2. Разделы форума

В AutoGarage созданы 8 разделов по автомобильной тематике:

| Раздел | Slug |
|--------|------|
| Ремонт двигателя | `engine` |
| Подвеска и тормоза | `suspension` |
| Кузовной ремонт | `body` |
| Электрика и электроника | `electrics` |
| Тюнинг и стайлинг | `tuning` |
| Шины и диски | `wheels` |
| ТО и обслуживание | `maintenance` |
| Покупка и продажа | `market` |

### 5.3. Миграции

```bash
python manage.py makemigrations  # Создать файлы миграций
python manage.py migrate         # Применить к базе данных
```

**Что происходит:**
- `makemigrations` — Django анализирует `models.py` и создаёт файл с инструкциями по изменению БД
- `migrate` — выполняет эти инструкции, создаёт или изменяет таблицы в базе

### 5.4. Создание суперпользователя

```bash
python manage.py createsuperuser
```

Суперпользователь имеет полный доступ к административной панели `/admin/`.

В проекте: логин `adm`, пароль `admin123`.

### 5.5. Настройка Admin

**`posts/admin.py`:**
```python
class PostAdmin(admin.ModelAdmin):
    list_display = ('pk', 'text', 'pub_date', 'author', 'group')
    search_fields = ('text',)
    list_filter = ('pub_date', 'group')
    list_editable = ('group',)
    empty_value_display = '-пусто-'

admin.site.register(Post, PostAdmin)
admin.site.register(Group)
```

- `list_display` — колонки в таблице списка
- `list_editable` — поля, редактируемые прямо в таблице
- `search_fields` — поиск в админке
- `list_filter` — фильтры справа

---

## 6. Пагинация

Пагинация разбивает длинный список на страницы.

**`posts/views.py`:**
```python
from django.core.paginator import Paginator

def index(request):
    post_list = Post.objects.all().order_by('-pub_date')
    paginator = Paginator(post_list, 10)          # 10 обсуждений на страницу
    page_number = request.GET.get('page')          # Номер страницы из URL (?page=2)
    page_obj = paginator.get_page(page_number)     # Объект страницы
    context = {'page_obj': page_obj}
    return render(request, 'posts/index.html', context)
```

**В шаблоне** подключается через `{% include 'includes/paginator.html' %}`.

---

## 7. Поиск по обсуждениям с поддержкой склонений

### 7.1. Проблема

SQLite не умеет сравнивать кириллические буквы без учёта регистра — функция `LOWER()` в SQLite работает только для латиницы. Поэтому стандартный `icontains` не находил "Приора" при поиске "приора".

Вторая проблема — русские слова меняют окончания: "Приора", "Приоре", "Приору". Поиск по точному слову не находил все варианты.

### 7.2. Решение

**Python-уровневая фильтрация** — Python умеет правильно переводить кириллицу в нижний регистр.

**Стемминг** — обрезаем окончание слова перед поиском:

```python
def index(request):
    query = request.GET.get('q', '')
    all_posts = Post.objects.all().order_by('-pub_date').select_related('author', 'group')

    if query:
        q = query.lower()
        # Стемминг: обрезаем окончание в зависимости от длины слова
        if len(q) >= 8:
            search_term = q[:-2]  # "приводной" → "приводн"
        elif len(q) >= 5:
            search_term = q[:-1]  # "приора" → "приор"
        else:
            search_term = q       # "авто" → "авто" (не обрезаем)

        # Python-уровневая фильтрация (обходим ограничение SQLite)
        post_list = [p for p in all_posts if search_term in p.text.lower()]
    else:
        post_list = list(all_posts)

    context = {
        'page_obj': page_obj,
        'query': query,
        'search_term': search_term if query else '',
    }
```

**Почему это работает:**
- `p.text.lower()` — Python правильно переводит "Приоре" → "приоре"
- `search_term in p.text.lower()` — ищем стем "приор" в тексте
- Находит "Приоре", "Приора", "Приору", "приорой" — все формы слова

### 7.3. Подсветка найденных слов

**`posts/templatetags/post_extras.py`:**
```python
import re
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def highlight(text, query):
    if not query or not text:
        return text
    escaped_query = re.escape(query)
    # Ищем стем + следующие кириллические буквы (чтобы подсветить всё слово)
    pattern = re.compile(f'({escaped_query}[а-яёa-z]*)', re.IGNORECASE)
    highlighted = pattern.sub(r'<span class="highlight">\1</span>', str(text))
    return mark_safe(highlighted)
```

**В шаблоне:**
```html
{% load post_extras %}
<p>{{ post.text|highlight:search_term }}</p>
```

**CSS:**
```css
.highlight {
    background-color: #ffeb3b;
    font-weight: bold;
    padding: 0 2px;
    border-radius: 3px;
}
```

---

## 8. Система регистрации и авторизации

### 8.1. Приложение users

```bash
python manage.py startapp users
```

**`users/urls.py`:**
```python
urlpatterns = [
    path('signup/', views.SignUp.as_view(), name='signup'),
    path('logout/', LogoutView.as_view(template_name='users/logged_out.html'), name='logout'),
    path('login/', LoginView.as_view(template_name='users/login.html'), name='login'),
    path('confirm/<str:token>/', views.confirm_email, name='confirm_email'),
]
```

### 8.2. Форма регистрации

**`users/forms.py`:**
```python
class CreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
```

`UserCreationForm` — готовая форма от Django. Мы наследуемся от неё и добавляем поля имени и email.

### 8.3. Настройки в settings.py

```python
LOGIN_URL = 'users:login'           # Куда перенаправлять неавторизованных
LOGIN_REDIRECT_URL = 'posts:index'  # Куда перенаправлять после входа
LOGOUT_REDIRECT_URL = 'posts:index' # Куда перенаправлять после выхода

# Файловый бэкенд — письма сохраняются в папку (для демонстрации)
EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'
EMAIL_FILE_PATH = os.path.join(BASE_DIR, 'sent_emails')
```

---

## 9. Подтверждение email при регистрации

### 9.1. Как это работает

1. Пользователь регистрируется → аккаунт создаётся с `is_active=False`
2. На email отправляется письмо со ссылкой (в демо-режиме — сохраняется в файл)
3. Пользователь переходит по ссылке → аккаунт активируется (`is_active=True`)

### 9.2. Реализация

**`users/views.py`:**
```python
from django.core import signing
from django.core.mail import send_mail

CONFIRM_SALT = 'email-confirm'

class SignUp(CreateView):
    form_class = CreationForm
    template_name = 'users/signup.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False   # Аккаунт неактивен до подтверждения
        user.save()

        # Создаём подписанный токен с именем пользователя
        token = signing.dumps(user.username, salt=CONFIRM_SALT)
        confirm_url = self.request.build_absolute_uri(
            reverse('users:confirm_email', args=[token])
        )

        send_mail(
            subject='Подтверждение регистрации на AutoGarage',
            message=f'Привет, {user.username}!\n\n'
                    f'Для активации аккаунта перейди по ссылке:\n{confirm_url}\n\n'
                    f'Ссылка действительна 24 часа.',
            from_email='noreply@autogarage.ru',
            recipient_list=[user.email],
        )
        return render(self.request, 'users/confirm_sent.html', {'email': user.email})


def confirm_email(request, token):
    try:
        # Расшифровываем токен (max_age=86400 — 24 часа)
        username = signing.loads(token, salt=CONFIRM_SALT, max_age=86400)
        user = User.objects.get(username=username)
        if not user.is_active:
            user.is_active = True
            user.save()
        return render(request, 'users/confirm_success.html', {'user': user})
    except signing.SignatureExpired:
        return render(request, 'users/confirm_error.html',
                      {'reason': 'Ссылка устарела (прошло более 24 часов).'})
    except (signing.BadSignature, User.DoesNotExist):
        return render(request, 'users/confirm_error.html',
                      {'reason': 'Недействительная ссылка.'})
```

**Что здесь происходит:**
- `signing.dumps()` — шифрует имя пользователя в безопасный токен
- `signing.loads(..., max_age=86400)` — расшифровывает и проверяет срок (24 часа)
- `is_active=False` — пользователь не может войти до подтверждения
- В демо-режиме письмо сохраняется в папку `sent_emails/`

---

## 10. Создание, редактирование и удаление обсуждений

### 10.1. Декоратор @login_required

```python
from django.contrib.auth.decorators import login_required

@login_required
def post_create(request):
    """Создание обсуждения (только для авторизованных)"""
    form = PostForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user  # Автор — текущий пользователь
        post.save()
        return redirect('posts:profile', username=request.user.username)
    return render(request, 'posts/post_form.html', {'form': form})
```

`@login_required` — если пользователь не авторизован, перенаправляет на страницу входа. Избавляет от необходимости писать проверку вручную в каждой функции.

### 10.2. Редактирование (только для автора)

```python
@login_required
def post_edit(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('posts:post_detail', post_id=post_id)
    form = PostForm(request.POST or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('posts:profile', username=request.user.username)
    return render(request, 'posts/post_form.html',
                  {'form': form, 'is_edit': True, 'post_id': post_id})
```

`instance=post` — заполняет форму данными существующего обсуждения для редактирования.

### 10.3. Удаление (только для автора)

```python
@login_required
def post_delete(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('posts:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('posts:profile', username=request.user.username)
    return render(request, 'posts/post_confirm_delete.html', {'post': post})
```

Перед удалением показывается страница подтверждения — защита от случайного удаления.

### 10.4. Форма PostForm

**`posts/forms.py`:**
```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('text', 'group')
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'group': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_text(self):
        data = self.cleaned_data['text']
        if not data or data.strip() == '':
            raise ValidationError('Текст обсуждения не может быть пустым!')
        return data
```

`ModelForm` автоматически создаёт поля формы на основе модели. `clean_text()` — кастомная валидация: не пропускает пустой текст и текст из пробелов.

---

## 11. Кастомные страницы ошибок

### 11.1. Зачем нужны

Стандартные страницы ошибок Django выглядят как обычный текст. Мы создали кастомные страницы в стиле AutoGarage.

### 11.2. Реализация

**`core/views.py`:**
```python
def page_not_found(request, exception):
    """Страница 404 — не найдено"""
    return render(request, 'core/404.html', {'path': request.path}, status=404)

def csrf_failure(request, reason=''):
    """Страница 403 — ошибка CSRF"""
    return render(request, 'core/403csrf.html', status=403)
```

**Подключение в `yatube/urls.py`:**
```python
handler404 = core_views.page_not_found
handler403 = core_views.csrf_failure
```

- **404** — страница с иконкой машины и текстом "Страница уехала в неизвестном направлении"
- **403** — страница с щитом и объяснением ошибки CSRF-токена

---

## 12. Навигация: поиск разделов и участников

### 12.1. Список всех разделов

```python
def groups_list(request):
    groups = Group.objects.all().order_by('title')
    for group in groups:
        group.posts_count = group.posts.count()
    paginator = Paginator(groups, 12)
    # ...
```

### 12.2. Поиск разделов

```python
def group_search(request):
    query = request.GET.get('q', '')
    groups = Group.objects.all()
    if query:
        groups = groups.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).order_by('title')
    # ...
```

`Q` — объект для составных запросов. `|` — логическое ИЛИ: ищет совпадение в названии или описании.

### 12.3. Поиск участников

```python
def profile_search(request):
    query = request.GET.get('q', '')
    users = User.objects.all()
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).order_by('username')
    # ...
```

---

## 13. Контекст-процессоры

**`core/context_processors/year.py`:**
```python
import datetime

def year(request):
    """Добавляет текущий год во все шаблоны"""
    return {'year': datetime.datetime.now().year}
```

Контекст-процессоры добавляют переменные во все шаблоны сразу, без необходимости передавать их из каждой view-функции. В подвале сайта используется `{{ year }}`.

---

## 14. Статические страницы (приложение about)

```python
from django.views.generic.base import TemplateView

class AboutAuthorView(TemplateView):
    template_name = 'about/author.html'

class AboutTechView(TemplateView):
    template_name = 'about/tech.html'
```

`TemplateView` — встроенный класс для простых страниц. Обрабатывает GET-запрос и возвращает шаблон без дополнительного кода.

**Страница "Об авторе"** содержит информацию об авторе проекта: Absolut, GitHub и Telegram.

---

## 15. Тестирование проекта

### 15.1. Структура тестов

```
posts/tests/
├── __init__.py
├── test_models.py    # Тесты моделей Post и Group
├── test_forms.py     # Тесты формы PostForm
└── test_views.py     # Тесты view-функций
```

### 15.2. Тесты моделей

```python
class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser')
        self.group = Group.objects.create(
            title='Тестовый раздел', slug='test-slug', description='Описание'
        )
        self.post = Post.objects.create(
            text='Обсуждение про Приору', author=self.user, group=self.group
        )

    def test_post_verbose_names(self):
        """Проверяем verbose_name полей модели."""
        field_verbose = Post._meta.get_field('text').verbose_name
        self.assertEqual(field_verbose, 'Текст обсуждения')
```

### 15.3. Тесты форм

```python
class PostFormTest(TestCase):
    def test_empty_text_invalid(self):
        form = PostForm(data={'text': ''})
        self.assertFalse(form.is_valid())

    def test_whitespace_text_invalid(self):
        form = PostForm(data={'text': '   '})
        self.assertFalse(form.is_valid())
```

### 15.4. Тесты view-функций

```python
class PostViewsTest(TestCase):
    def test_create_post_redirects_unauthorized(self):
        """Неавторизованный пользователь перенаправляется на страницу входа"""
        response = self.client.get(reverse('posts:post_create'))
        self.assertRedirects(response, '/auth/login/?next=/create/')

    def test_profile_page_accessible(self):
        """Страница профиля доступна"""
        response = self.client.get(
            reverse('posts:profile', args=['testuser'])
        )
        self.assertEqual(response.status_code, 200)
```

### 15.5. Запуск тестов

```bash
python manage.py test          # Все тесты
python manage.py test posts    # Только приложение posts
python manage.py test -v 2     # Подробный вывод
```

### 15.6. Результат

```
Ran 18 tests in 0.164s
OK
```

---

## Итог проекта

В результате работы создан полноценный автомобильный форум **AutoGarage** со следующими возможностями:

| Функциональность | Реализация |
|-----------------|------------|
| Лента обсуждений с пагинацией | `Paginator`, `page_obj` |
| 8 тематических разделов | Модель `Group` |
| Поиск с поддержкой склонений | Python-уровневый стемминг |
| Подсветка результатов поиска | Кастомный templatetag `highlight` |
| Регистрация с подтверждением email | `django.core.signing` |
| Создание / редактирование / удаление | `@login_required`, `PostForm` |
| Профили участников | View `profile` |
| Поиск участников и разделов | `Q`-объекты Django ORM |
| Кастомные 404 и 403 страницы | `handler404`, `handler403` |
| Административная панель | `ModelAdmin` |
| 18 автоматических тестов | `django.test.TestCase` |
| Адаптивный дизайн | Bootstrap 5, кастомный CSS |
