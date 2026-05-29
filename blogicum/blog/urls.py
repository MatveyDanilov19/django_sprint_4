from django.urls import path

from . import views

app_name = 'blog'


urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:username>/', views.ProfileView.as_view(), name='profile'),
    path('profile/<str:username>/edit/', views.ProfileEditView.as_view(), name='edit_profile'),
    path('posts/create/', views.PostCreateView.as_view(), name='create_post'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('posts/<int:pk>/edit/', views.PostUpdateView.as_view(), name='edit_post'),
    path('posts/<int:pk>/delete/', views.PostDeleteView.as_view(), name='delete_post'),
    path('posts/<int:pk>/comment/', views.CommentCreateView.as_view(), name='add_comment'),
    path('posts/<int:post_pk>/edit_comment/<int:comment_pk>/', 
         views.CommentUpdateView.as_view(), name='edit_comment'),
    path('posts/<int:post_pk>/delete_comment/<int:comment_pk>/', 
         views.CommentDeleteView.as_view(), name='delete_comment'),
    path('category/<slug:slug>/', views.CategoryPostsView.as_view(), name='category_posts'),
]
