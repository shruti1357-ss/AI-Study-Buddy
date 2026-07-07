from django.contrib import admin
from .models import UserProfile, ContactMessage, Notes, Summary, Quiz, Flashcard, ChatHistory

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'first_name', 'last_name', 'join_date')
    search_fields = ('user__username', 'first_name', 'last_name')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('created_at',)

@admin.register(Notes)
class NotesAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'uploaded_at')
    search_fields = ('title', 'user__username')
    readonly_fields = ('uploaded_at',)

@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ('notes', 'created_at')
    search_fields = ('notes__title',)
    readonly_fields = ('created_at',)

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('notes', 'num_questions', 'difficulty', 'created_at')
    search_fields = ('notes__title',)
    readonly_fields = ('created_at',)

@admin.register(Flashcard)
class FlashcardAdmin(admin.ModelAdmin):
    list_display = ('notes', 'created_at')
    search_fields = ('notes__title',)
    readonly_fields = ('created_at',)

@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ('notes', 'user', 'created_at')
    search_fields = ('notes__title', 'user__username', 'message', 'response')
    readonly_fields = ('created_at',)
