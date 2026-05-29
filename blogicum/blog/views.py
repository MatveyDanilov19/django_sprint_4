from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from blog.models import Post, Category, Comment
from django.utils import timezone
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView
)
from django.urls import reverse_lazy, reverse
from django.contrib.auth import get_user_model
from .forms import PostForm, CommentForm
from django.contrib.auth import logout
from django.db.models import Count
from django.core.paginator import Paginator

#-----------------------------------ПОТОМ ПОПРОБОВАТЬ ПОМЕНЯТЬ reverse на reverse_lazy 
User = get_user_model()

class ProfileView(ListView):
    model = Post
    template_name = 'blog/profile.html'
    context_object_name = 'page_obj'
    paginate_by = 10
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        self.profile_user = get_object_or_404(User, username=username)
        
        if self.request.user == self.profile_user:
            return Post.objects.filter(
                author=self.profile_user
            ).select_related('category', 'location', 'author').order_by('-pub_date')
        
        return Post.objects.filter(
            author=self.profile_user,
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True
        ).select_related('category', 'location', 'author').order_by('-pub_date')
    
    def get_context_data(self, **kwargs):
        queryset = self.get_queryset()
        paginator = Paginator(queryset, self.paginate_by)
        page_number = self.request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)

        context = super().get_context_data(**kwargs)
        context['profile'] = self.profile_user
        context['page_obj'] = page_obj
        context['paginator'] = paginator
        return context
    
    
class ProfileEditView(UpdateView):
    
    model = User
    fields = ('username', 'first_name', 'last_name', 'email')
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user
    
    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user.username])



class IndexView(ListView):
    model = Post
    template_name = 'blog/index.html'
    paginate_by = 10
    
    def get_queryset(self):
        return Post.published.select_related(
            'author', 'category', 'location'
        ).annotate(
            comment_count=Count('comments')
        ).order_by('-pub_date')
    
    def get_context_data(self, **kwargs):
        queryset = self.get_queryset()
        paginator = Paginator(queryset, self.paginate_by)
        page_number = self.request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        
        context = super().get_context_data(**kwargs)
        context['page_obj'] = page_obj
        context['paginator'] = paginator
        
        return context

class CategoryPostsView(ListView):
    model = Post
    template_name = 'blog/category.html'
    context_object_name = 'page_obj'
    paginate_by = 10
    
    def get_queryset(self):
        now = timezone.now()
        
        self.category = get_object_or_404(
            Category,
            slug=self.kwargs['slug'],
            is_published=True
        )
        
        return Post.objects.filter(
            category=self.category,
            is_published=True,
            pub_date__lte=now,
            category__is_published=True
        ).select_related(
            'author',
            'category',
            'location'
        ).order_by('-pub_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        queryset = self.get_queryset()
        
        paginator = Paginator(queryset, self.paginate_by)
        page_number = self.request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        
        context['category'] = self.category
        context['page_obj'] = page_obj
        context['paginator'] = paginator
        
        return context

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user.username])

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    
    def get_queryset(self):
        return Post.objects.filter(author=self.request.user)
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def get_success_url(self):
        return reverse('blog:post_detail', args=[self.object.pk])

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'blog/create.html'
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user.username])

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/detail.html'
    context_object_name = 'post'
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Post.objects.select_related('author', 'category', 'location')
        return Post.published.select_related('author', 'category', 'location')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comments.select_related('author')
        context['form'] = CommentForm()
        return context



class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.post = get_object_or_404(Post, pk=self.kwargs['pk'])
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('blog:post_detail', args=[self.kwargs['pk']])
    


class CommentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_pk'
    
    def test_func(self):
        comment = self.get_object()
        return self.request.user == comment.author
    
    def get_success_url(self):
        return reverse('blog:post_detail', args=[self.kwargs['post_pk']])
    


class CommentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_pk'
    
    def test_func(self):
        comment = self.get_object()
        return self.request.user == comment.author
    
    def get_success_url(self):
        return reverse('blog:post_detail', args=[self.kwargs['post_pk']])


def logout_view(request):
    logout(request)
    return redirect('blog:index')
