from django.urls import path
from .views import (
    MyModelListView, MyModelDetailView,
    MyModelCreateView, MyModelUpdateView, MyModelDeleteView,
    PostListView
)

app_name = 'myapp'

urlpatterns = [
    path('', MyModelListView.as_view(), name='my-list'),
    path('<int:pk>/', MyModelDetailView.as_view(), name='my-detail'),
    path('create/', MyModelCreateView.as_view(), name='my-create'),
    path('<int:pk>/update/', MyModelUpdateView.as_view(), name='my-update'),
    path('<int:pk>/delete/', MyModelDeleteView.as_view(), name='my-delete'),
    path('posts/', PostListView.as_view(), name='post-list'),
]
