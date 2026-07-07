import os
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Notes, Summary, Quiz, Flashcard, ChatHistory, ContactMessage, UserProfile
from .forms import RegisterForm, LoginForm, ContactForm, NoteUploadForm, UserProfileForm
from .utils import (
    extract_text_from_pdf, 
    extract_text_from_docx, 
    generate_ai_summary, 
    generate_ai_quiz, 
    generate_ai_flashcards, 
    query_ai_chatbot
)

# --- PUBLIC VIEWS ---

def home(request):
    """Renders the landing home page."""
    return render(request, 'study/public/home.html')

def features(request):
    """Renders the detailed features page."""
    return render(request, 'study/public/features.html')

def pricing(request):
    """Renders the pricing options page."""
    return render(request, 'study/public/pricing.html')

def about(request):
    """Renders the about page."""
    return render(request, 'study/public/about.html')

def contact(request):
    """Renders the contact page and handles form submissions."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your message has been sent successfully.")
            return redirect('study:contact')
    else:
        form = ContactForm()
    return render(request, 'study/public/contact.html', {'form': form})

def register_view(request):
    """Handles new user registrations."""
    if request.user.is_authenticated:
        return redirect('study:dashboard')
        
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Also populate UserProfile names
            profile = user.userprofile
            profile.first_name = form.cleaned_data['first_name']
            profile.last_name = form.cleaned_data['last_name']
            profile.save()
            
            login(request, user)
            messages.success(request, f"Welcome to AI Study Buddy, {user.first_name}!")
            return redirect('study:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'study/public/register.html', {'form': form})

def login_view(request):
    """Handles user authentication with support for username or email login."""
    if request.user.is_authenticated:
        return redirect('study:dashboard')
        
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data['remember_me']
            
            # Resolve username if email is provided
            username = username_or_email
            if '@' in username_or_email:
                try:
                    user_obj = User.objects.get(email__iexact=username_or_email)
                    username = user_obj.username
                except User.DoesNotExist:
                    pass
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                if not remember_me:
                    request.session.set_expiry(0) # Expire on browser close
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect('study:dashboard')
            else:
                messages.error(request, "Invalid username/email or password.")
    else:
        form = LoginForm()
    return render(request, 'study/public/login.html', {'form': form})

def logout_view(request):
    """Logs the user out."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('study:home')


# --- PROTECTED DASHBOARD VIEWS ---

@login_required
def dashboard(request):
    """Renders the student dashboard home with stats and recent activities."""
    user = request.user
    
    # Statistics calculations
    notes_count = Notes.objects.filter(user=user).count()
    summaries_count = Summary.objects.filter(notes__user=user).count()
    quizzes_count = Quiz.objects.filter(notes__user=user).count()
    flashcards_count = Flashcard.objects.filter(notes__user=user).count()
    
    # Recent activity stream
    recent_notes = Notes.objects.filter(user=user).order_by('-uploaded_at')[:3]
    recent_quizzes = Quiz.objects.filter(notes__user=user).order_by('-created_at')[:3]
    recent_summaries = Summary.objects.filter(notes__user=user).order_by('-created_at')[:3]
    
    activities = []
    for n in recent_notes:
        activities.append({
            'type': 'Upload',
            'desc': f"Uploaded notes: {n.title}",
            'time': n.uploaded_at,
            'icon': 'fa-file-upload',
            'color': 'primary'
        })
    for q in recent_quizzes:
        activities.append({
            'type': 'Quiz',
            'desc': f"Generated a {q.num_questions}-question quiz for {q.notes.title}",
            'time': q.created_at,
            'icon': 'fa-lightbulb',
            'color': 'warning'
        })
    for s in recent_summaries:
        activities.append({
            'type': 'Summary',
            'desc': f"Generated AI Summary for {s.notes.title}",
            'time': s.created_at,
            'icon': 'fa-file-alt',
            'color': 'success'
        })
        
    # Sort activities by timestamp descending
    activities = sorted(activities, key=lambda x: x['time'], reverse=True)[:5]
    
    context = {
        'notes_count': notes_count,
        'summaries_count': summaries_count,
        'quizzes_count': quizzes_count,
        'flashcards_count': flashcards_count,
        'activities': activities
    }
    return render(request, 'study/dashboard/dashboard.html', context)

@login_required
def upload_notes(request):
    """Handles study notes upload, auto text extraction, and list/delete."""
    user = request.user
    notes_list = Notes.objects.filter(user=user).order_by('-uploaded_at')
    
    if request.method == 'POST':
        form = NoteUploadForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = user
            note.save() # Saves file first to get path
            
            # Extract text content based on file extension
            file_path = note.file.path
            file_ext = os.path.splitext(note.file.name)[1].lower()
            
            extracted_text = ""
            if file_ext == '.pdf':
                extracted_text = extract_text_from_pdf(file_path)
            elif file_ext == '.docx':
                extracted_text = extract_text_from_docx(file_path)
                
            if not extracted_text:
                extracted_text = "No extractable text found in the file."
                
            note.extracted_text = extracted_text
            note.save()
            
            messages.success(request, f"Notes '{note.title}' uploaded and parsed successfully!")
            return redirect('study:upload_notes')
    else:
        form = NoteUploadForm()
        
    return render(request, 'study/dashboard/upload_notes.html', {
        'form': form,
        'notes_list': notes_list
    })

@login_required
def delete_notes(request, note_id):
    """Deletes notes record and file."""
    note = get_object_or_404(Notes, id=note_id, user=request.user)
    title = note.title
    
    # Delete file from storage
    if note.file and os.path.exists(note.file.path):
        try:
            os.remove(note.file.path)
        except Exception as e:
            print(f"Error deleting file: {e}")
            
    note.delete()
    messages.success(request, f"Notes '{title}' deleted successfully.")
    return redirect('study:upload_notes')

@login_required
def ai_summary(request):
    """Handles generating and displaying summaries for selected study notes."""
    user = request.user
    notes_list = Notes.objects.filter(user=user).order_by('title')
    
    selected_note = None
    summary = None
    loading_summary = False
    
    note_id = request.GET.get('note')
    regenerate = request.GET.get('regenerate') == 'true'
    if note_id:
        selected_note = get_object_or_404(Notes, id=note_id, user=user)
        if regenerate:
            Summary.objects.filter(notes=selected_note).delete()
        # Check if summary exists, else generate
        try:
            summary = Summary.objects.get(notes=selected_note)
        except Summary.DoesNotExist:
            if not selected_note.extracted_text or selected_note.extracted_text == "No extractable text found in the file.":
                messages.warning(request, "This note has no text to summarize.")
            else:
                summary_data = generate_ai_summary(selected_note.extracted_text)
                summary = Summary.objects.create(
                    notes=selected_note,
                    short_summary=summary_data.get('short_summary', ''),
                    detailed_summary=summary_data.get('detailed_summary', ''),
                    key_points=summary_data.get('key_points', ''),
                    important_concepts=summary_data.get('important_concepts', '')
                )
                messages.success(request, f"AI Summary for '{selected_note.title}' generated successfully!")
                
    return render(request, 'study/dashboard/ai_summary.html', {
        'notes_list': notes_list,
        'selected_note': selected_note,
        'summary': summary
    })

@login_required
def quiz_generator(request):
    """Allows creating quizzes with specific options or view previous quizzes."""
    user = request.user
    notes_list = Notes.objects.filter(user=user).order_by('title')
    past_quizzes = Quiz.objects.filter(notes__user=user).order_by('-created_at')
    
    if request.method == 'POST':
        note_id = request.POST.get('note')
        num_questions = int(request.POST.get('num_questions', 5))
        difficulty = request.POST.get('difficulty', 'Medium')
        
        note = get_object_or_404(Notes, id=note_id, user=user)
        
        if not note.extracted_text or note.extracted_text == "No extractable text found in the file.":
            messages.warning(request, "Selected notes do not have extractable text.")
            return redirect('study:quiz_generator')
            
        questions = generate_ai_quiz(note.extracted_text, num_questions, difficulty)
        
        if questions:
            quiz = Quiz.objects.create(
                notes=note,
                num_questions=num_questions,
                difficulty=difficulty,
                questions_data=questions
            )
            messages.success(request, "Quiz generated successfully!")
            return redirect('study:view_quiz', quiz_id=quiz.id)
        else:
            messages.error(request, "Could not generate quiz from the notes. Please try again.")
            
    return render(request, 'study/dashboard/quiz_generator.html', {
        'notes_list': notes_list,
        'past_quizzes': past_quizzes
    })

@login_required
def view_quiz(request, quiz_id):
    """Renders the quiz review page where students answer and grade using JS."""
    quiz = get_object_or_404(Quiz, id=quiz_id, notes__user=request.user)
    return render(request, 'study/dashboard/view_quiz.html', {
        'quiz': quiz
    })

@login_required
def flashcards(request):
    """Generates flashcards for a note or displays them in an animated deck."""
    user = request.user
    notes_list = Notes.objects.filter(user=user).order_by('title')
    
    selected_note = None
    flashcard_deck = None
    
    note_id = request.GET.get('note')
    regenerate = request.GET.get('regenerate') == 'true'
    if note_id:
        selected_note = get_object_or_404(Notes, id=note_id, user=user)
        if regenerate:
            Flashcard.objects.filter(notes=selected_note).delete()
        # Fetch the latest deck or generate new
        flashcard_deck = Flashcard.objects.filter(notes=selected_note).first()
        
        if not flashcard_deck:
            if not selected_note.extracted_text or selected_note.extracted_text == "No extractable text found in the file.":
                messages.warning(request, "Selected notes do not contain text.")
            else:
                data = generate_ai_flashcards(selected_note.extracted_text)
                if data:
                    flashcard_deck = Flashcard.objects.create(
                        notes=selected_note,
                        questions_answers_data=data
                    )
                    messages.success(request, f"Generated {len(data)} flashcards successfully!")
                else:
                    messages.error(request, "Failed to generate flashcards.")
                    
    return render(request, 'study/dashboard/flashcards.html', {
        'notes_list': notes_list,
        'selected_note': selected_note,
        'flashcard_deck': flashcard_deck
    })

@login_required
def ai_chatbot(request):
    """Renders the doubt solver chat page and displays history."""
    user = request.user
    notes_list = Notes.objects.filter(user=user).order_by('title')
    
    selected_note = None
    history = []
    
    note_id = request.GET.get('note')
    if note_id:
        selected_note = get_object_or_404(Notes, id=note_id, user=user)
        history = ChatHistory.objects.filter(notes=selected_note, user=user).order_by('created_at')
        
    return render(request, 'study/dashboard/ai_chatbot.html', {
        'notes_list': notes_list,
        'selected_note': selected_note,
        'history': history
    })

@login_required
def chatbot_message(request):
    """Endpoint for handling chatbot queries and returning Gemini responses."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method.'}, status=400)
        
    try:
        data = json.loads(request.body)
        note_id = data.get('note_id')
        user_message = data.get('message', '').strip()
        
        if not note_id or not user_message:
            return JsonResponse({'error': 'Parameters missing.'}, status=400)
            
        note = get_object_or_404(Notes, id=note_id, user=request.user)
        
        # Pull recent chat history for context (role: user/model)
        recent_chats = ChatHistory.objects.filter(notes=note, user=request.user).order_by('created_at')[:10]
        history_list = []
        for chat in recent_chats:
            history_list.append({'role': 'user', 'message': chat.message})
            history_list.append({'role': 'model', 'message': chat.response})
            
        # Get response from Gemini
        ai_response = query_ai_chatbot(note.extracted_text, history_list, user_message)
        
        # Save to database
        ChatHistory.objects.create(
            notes=note,
            user=request.user,
            message=user_message,
            response=ai_response
        )
        
        return JsonResponse({
            'message': user_message,
            'response': ai_response
        })
    except Exception as e:
        print(f"Chatbot error: {e}")
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def clear_chatbot_history(request, note_id):
    """Clears chatbot history for the specified note."""
    note = get_object_or_404(Notes, id=note_id, user=request.user)
    ChatHistory.objects.filter(notes=note, user=request.user).delete()
    messages.success(request, "Chat history cleared successfully!")
    return redirect(f"{reverse('study:ai_chatbot')}?note={note.id}")

@login_required
def profile(request):
    """Allows user to see join stats and update name, bio, and profile picture."""
    user = request.user
    user_profile = user.userprofile
    
    notes_count = Notes.objects.filter(user=user).count()
    quizzes_count = Quiz.objects.filter(notes__user=user).count()
    flashcards_count = Flashcard.objects.filter(notes__user=user).count()
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            prof = form.save(commit=False)
            # Sync back first/last name to standard Django User
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.save()
            prof.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('study:profile')
    else:
        # Prepopulate with User's first/last name
        form = UserProfileForm(instance=user_profile, initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
        })
        
    return render(request, 'study/dashboard/profile.html', {
        'form': form,
        'notes_count': notes_count,
        'quizzes_count': quizzes_count,
        'flashcards_count': flashcards_count
    })
