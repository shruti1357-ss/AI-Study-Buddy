from django.urls import path
from . import views

app_name = 'study'

urlpatterns = [
    # Public urls
    path('', views.home, name='home'),
    path('features/', views.features, name='features'),
    path('pricing/', views.pricing, name='pricing'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard urls
    path('dashboard/', views.dashboard, name='dashboard'),
    path('notes/', views.upload_notes, name='upload_notes'),
    path('notes/delete/<int:note_id>/', views.delete_notes, name='delete_notes'),
    path('summary/', views.ai_summary, name='ai_summary'),
    path('quiz/', views.quiz_generator, name='quiz_generator'),
    path('quiz/view/<int:quiz_id>/', views.view_quiz, name='view_quiz'),
    path('flashcards/', views.flashcards, name='flashcards'),
    path('chatbot/', views.ai_chatbot, name='ai_chatbot'),
    path('chatbot/message/', views.chatbot_message, name='chatbot_message'),
    path('chatbot/clear/<int:note_id>/', views.clear_chatbot_history, name='clear_chatbot_history'),
    path('profile/', views.profile, name='profile'),
]
