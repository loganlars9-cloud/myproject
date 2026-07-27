from django.views.generic import (
    ListView, DetailView,
    CreateView, UpdateView, DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import MyModel, Post
from .forms import MyForm


class PostListView(ListView):
    model = Post
    template_name = 'myapp/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return Post.objects.select_related('author', 'author__profile')


class MyModelListView(ListView):
    model = MyModel
    template_name = 'myapp/list.html'
    context_object_name = 'items'
    paginate_by = 10

    def get_queryset(self):
        return MyModel.objects.filter(is_active=True).order_by('-created_at')


class MyModelDetailView(DetailView):
    model = MyModel
    template_name = 'myapp/detail.html'
    context_object_name = 'item'


class MyModelCreateView(LoginRequiredMixin, CreateView):
    model = MyModel
    form_class = MyForm
    template_name = 'myapp/form.html'
    success_url = reverse_lazy('myapp:my-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class MyModelUpdateView(LoginRequiredMixin, UpdateView):
    model = MyModel
    form_class = MyForm
    template_name = 'myapp/form.html'
    success_url = reverse_lazy('myapp:my-list')

    def get_queryset(self):
        return MyModel.objects.filter(created_by=self.request.user)


class MyModelDeleteView(LoginRequiredMixin, DeleteView):
    model = MyModel
    template_name = 'myapp/confirm_delete.html'
    success_url = reverse_lazy('myapp:my-list')

    def get_queryset(self):
        return MyModel.objects.filter(created_by=self.request.user)
