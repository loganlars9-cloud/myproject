# myproject

A Django CRUD application built with class-based views.

## Features

- Full CRUD (Create, Read, Update, Delete) for `MyModel`
- Class-based views with `LoginRequiredMixin` and owner-scoped access control
- HTML templates with base layout, list, detail, form, and delete confirmation
- 26 unit tests covering all views

## Setup

### 1. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install django
```

### 3. Apply migrations

```bash
python manage.py migrate
```

### 4. Create a superuser

```bash
python manage.py createsuperuser
```

### 5. Run the development server

```bash
python manage.py runserver
```

## URLs

| URL | View |
|-----|------|
| `/mymodel/` | List all items |
| `/mymodel/create/` | Create a new item |
| `/mymodel/<pk>/` | Item detail |
| `/mymodel/<pk>/update/` | Edit an item |
| `/mymodel/<pk>/delete/` | Delete an item |
| `/admin/` | Django admin |

## Running Tests

```bash
python manage.py test myapp --verbosity=2
```
