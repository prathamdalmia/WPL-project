from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('chats/', views.chats_view, name='chats'),
    
    # API endpoints
    path('api/user/', views.search_users, name='search_users'),
    path('api/chat/', views.fetch_chats, name='fetch_chats'),
    path('api/chat/access/', views.access_chat, name='access_chat'),
    path('api/chat/group/', views.create_group_chat, name='create_group_chat'),
    path('api/message/<int:chat_id>/', views.fetch_messages, name='fetch_messages'),
    path('api/message/', views.send_message, name='send_message'),
]
