import os
import json
import docx
from pypdf import PdfReader
import google.generativeai as genai

def extract_text_from_pdf(file_path):
    """Extracts text content from a PDF file."""
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text.strip()

def extract_text_from_docx(file_path):
    """Extracts text content from a DOCX file."""
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX: {e}")
    return text.strip()

def generate_ai_summary(text):
    """Generates a structured summary (short, detailed, key points, concepts) from the notes."""
    if not text:
        return {
            "short_summary": "No text content found in these notes.",
            "detailed_summary": "No text content found in these notes.",
            "key_points": "No content.",
            "important_concepts": "No content."
        }
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return {
            "short_summary": "This is a preview summary. To enable actual AI generation, please configure your `GEMINI_API_KEY` in the `.env` file.",
            "detailed_summary": "This is a detailed summary preview. In a fully configured environment, the Gemini AI API parses the uploaded file and synthesizes a structured review of the material. This covers all chapters, methodologies, formulas, and arguments contained in the text.",
            "key_points": "* **Gemini Integration Needed**: Please add the API key.\n* **Text Extracted Successfully**: We have read your file and saved the content in SQLite.\n* **Feature Ready**: Once the key is configured, summaries will be custom generated.",
            "important_concepts": "* **Extracted Text Storage**: The content from your PDFs/DOCXs is parsed and cached locally so we don't re-extract it.\n* **Local Fallback Mode**: Displays default tutoring cards when the AI is not connected."
        }

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        You are an expert academic tutor. Analyze the following study notes and generate:
        1. A short, concise summary (1-2 paragraphs).
        2. A detailed, comprehensive summary.
        3. Key points (markdown bullet list format).
        4. Important concepts and their explanations (markdown bullet list format).

        You must return the response in JSON format matching the following structure:
        {{
            "short_summary": "string",
            "detailed_summary": "string",
            "key_points": "string with markdown bullet points",
            "important_concepts": "string with markdown bullet points explaining key concepts"
        }}

        Here are the study notes:
        {text[:45000]}
        """
        
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error in Gemini summary: {e}")
        return {
            "short_summary": f"Failed to generate summary. Error: {str(e)}",
            "detailed_summary": "An error occurred while calling the Gemini API. Please check your network and API key settings.",
            "key_points": "* Error occurred during generation",
            "important_concepts": "* Troubleshooting: Check console logs or verify API quota limits."
        }

def generate_ai_quiz(text, num_questions, difficulty):
    """Generates multiple choice questions from the note contents using Gemini."""
    if not text:
        return []
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        # Return fallback quiz questions
        return [
            {
                "question": "What is the default database utilized by Django for local development?",
                "options": ["PostgreSQL", "MySQL", "MongoDB", "SQLite"],
                "answer": "SQLite"
            },
            {
                "question": "Which environment variable is required to connect to the Google Gemini API in this application?",
                "options": ["API_KEY", "GEMINI_API_KEY", "GOOGLE_KEY", "GEMINI_TOKEN"],
                "answer": "GEMINI_API_KEY"
            },
            {
                "question": "What library is used in Python to read and write Microsoft Word (.docx) files?",
                "options": ["pypdf", "python-docx", "openpyxl", "docx-reader"],
                "answer": "python-docx"
            },
            {
                "question": "Which Django model field type is used to store unstructured or large text blocks?",
                "options": ["CharField", "TextField", "FileField", "JSONField"],
                "answer": "TextField"
            },
            {
                "question": "What is the purpose of the Django post_save signal registered for the User model?",
                "options": ["To hash the password", "To send an registration email", "To automatically create a UserProfile", "To log the user login history"],
                "answer": "To automatically create a UserProfile"
            }
        ][:num_questions]
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        You are an academic test maker. Based on the following study notes text, create a quiz of {num_questions} questions.
        The quiz difficulty should be: {difficulty}.
        Each question must have exactly 4 multiple choice options.
        One option must be the correct answer. The options list must include the correct answer.
        
        Return the result in JSON format, as a list of question objects, like this:
        [
            {{
                "question": "Question text here?",
                "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
                "answer": "The exact string representing the correct option from the options list"
            }}
        ]
        
        Study Notes Text:
        {text[:45000]}
        """
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error in Gemini quiz generation: {e}")
        return [
            {
                "question": f"Error generating quiz. Details: {str(e)}",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "Option A"
            }
        ]

def generate_ai_flashcards(text):
    """Generates flashcard questions and answers using Gemini."""
    if not text:
        return []
        
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return [
            {"question": "What does PDF stand for?", "answer": "Portable Document Format"},
            {"question": "What Python library is used to read PDF files?", "answer": "pypdf"},
            {"question": "What Django settings setting links URL paths to media files?", "answer": "MEDIA_URL"},
            {"question": "What is Django's default ORM?", "answer": "Object-Relational Mapping (ORM) framework that maps models to SQL tables."},
            {"question": "What is Gemini AI?", "answer": "Google's next-generation family of multimodal AI models."}
        ]
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        Analyze the following study notes and generate a list of 6-10 high-quality flashcards containing key questions and answers.
        Return the result in JSON format, as a list of objects like this:
        [
            {{
                "question": "Question to test knowledge",
                "answer": "Brief, concise answer to the question"
            }}
        ]
        
        Study Notes Text:
        {text[:45000]}
        """
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error in Gemini flashcards: {e}")
        return [
            {"question": "Error occurred during generation", "answer": f"Details: {str(e)}"}
        ]

def query_ai_chatbot(text, history_list, user_query):
    """Answers doubt questions based strictly on the note text."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return "The Gemini API key is currently not set. Please configure it in your `.env` file to enable the fully functional AI Chatbot. (This is a placeholder chatbot response)."
        
    try:
        genai.configure(api_key=api_key)
        
        system_instruction = f"""
        You are a helpful academic study assistant. You answer student doubts about their uploaded study notes.
        You MUST answer questions based ONLY on the provided study notes context below.
        If the answer cannot be found or inferred from the notes, politely explain that you can only answer questions related to the study notes.
        Do not make up facts or use general knowledge outside the context.
        Keep your response friendly, clear, formatted in Markdown, and direct.
        
        Study Notes Context:
        {text[:50000]}
        """
        
        # Configure model with system instruction
        chat_model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=system_instruction
        )
        
        # Format history to Gemini's structure
        formatted_history = []
        for h in history_list[-12:]:
            formatted_history.append({
                "role": "user" if h['role'] == 'user' else 'model',
                "parts": [h['message']]
            })
            
        chat = chat_model.start_chat(history=formatted_history)
        response = chat.send_message(user_query)
        return response.text
    except Exception as e:
        print(f"Error in Gemini chatbot: {e}")
        return f"Sorry, I encountered an error while processing your request: {str(e)}"
