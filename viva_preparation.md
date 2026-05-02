# 🎓 Complete Viva Preparation Guide: AI-Based Smart Study Buddy

This document contains a comprehensive, categorized list of **every possible Viva question** an examiner might ask about your application, along with professional and technical answers.

---

## Category 1: Generative AI, LLMs, and Gemini API

### 1. What does your project do, and what is the core technology behind it?
**Answer:** "My project is an AI-powered Smart Study Buddy. It acts as a specialized virtual tutor that explains academic concepts, generates quizzes, and creates study plans. The core technology behind it is Generative AI, specifically utilizing Google's Gemini Large Language Model (LLM) through its API."

### 2. What is an LLM (Large Language Model)?
**Answer:** "An LLM is a type of artificial intelligence trained on massive amounts of text data. It understands context, grammar, and facts, allowing it to predict and generate human-like text responses based on the input prompt."

### 3. What is the difference between normal AI/Machine Learning and Generative AI?
**Answer:** "Traditional Machine Learning is usually predictive or analytical (like predicting house prices or classifying spam). Generative AI, on the other hand, creates *new* content—like writing new text, code, or images—based on the patterns it learned during training."

### 4. What is Prompt Engineering, and how did you use it?
**Answer:** "Prompt Engineering is the science of structuring text so that an AI model can understand and respond optimally. I used it heavily in my code by applying a `SYSTEM_PROMPT` to restrict the AI to act only as an academic tutor, forbidding it from casual conversation."

### 5. What do the parameters `temperature` and `top_p` do in your code?
**Answer:** 
- **Temperature (0.5):** Controls the randomness or creativity of the output. 0 is very strict and repetitive, 1 is highly creative. 0.5 balances factual accuracy (needed for academics) with natural language.
- **Top-p (0.9):** Determines the variety of words the AI considers. 0.9 tells the AI to only pick words from the top 90% most probable options, preventing it from utilizing obscure or incorrect vocabulary.

### 6. Why did you use Google Gemini instead of OpenAI, or instead of a local model?
**Answer:** "I used Google Gemini because it provides a powerful, highly accurate, and free tier API suitable for development. Using a cloud API rather than a local model ensures that my application runs fast on any computer without needing an expensive GPU."

---

## Category 2: Streamlit & Web Architecture

### 7. Why did you choose Streamlit over HTML/CSS/JavaScript?
**Answer:** "Streamlit is an open-source Python framework designed for rapid web app development for Machine Learning and Data Science. I chose it because it allowed me to build a clean, responsive, and interactive web application 100% in Python, seamlessly connecting UI elements directly to my Python backend logic."

### 8. Explain how Streamlit's execution model works. 
**Answer:** "Streamlit has a unique execution model: from top to bottom. Every time a user interacts with a widget (like clicking a button or typing in an input), Streamlit immediately restarts the entire Python script from line 1 and re-runs it with the new user input."

### 9. If Streamlit restarts the script every time, how does your Chatbot remember the chat history?
**Answer:** "To bypass Streamlit's native top-to-bottom reset, I used `st.session_state`. This is a built-in memory dictionary that persists data between re-runs. I save every chat message into `st.session_state.messages` so it doesn't get erased when the app reloads."

### 10. Could this application handle 1,000 users at the same time?
**Answer:** "On a basic local server, no. But if deployed to Streamlit Community Cloud or an AWS/GCP server container, yes. Streamlit creates a unique `session_state` thread for every distinct browser tab/user that connects, meaning User A's chat history will not interfere with User B's chat history."

---

## Category 3: Python, APIs, and Code Logic

### 11. What is an API? How does your system connect to it?
**Answer:** "API stands for Application Programming Interface. It’s a bridge that allows two software programs to communicate. My project communicates with Google's servers over the internet by sending an HTTP payload containing my prompt and API key. Google processes it on their supercomputers and sends back a JSON response, which my Python code parses and displays."

### 12. In your code, you wrote `genai.list_models()`. Why read models dynamically instead of hardcoding a name?
**Answer:** "Cloud LLM models change versions very rapidly (e.g., v1, v1.5, v2). If an older model is deprecated, hardcoding the model's name will cause a 404 Not Found crash. By iterating through `list_models()` and matching strings like 'flash' or 'pro', my application dynamically future-proofs itself against Google's version updates."

### 13. How did you handle errors and exceptions in your code?
**Answer:** "I implemented a `try-except` block around the API call phase (`get_ai_response`). If the user enters a broken API key, their internet drops, or Google servers crash, the application won't abruptly terminate. Instead, the `except` block catches the error and cleanly displays it using `st.error()`."

### 14. What is `requirements.txt` used for?
**Answer:** "It is a standard Python text file that lists all external libraries (like `streamlit` and `google-generativeai`) and their minimum versions required to run the project. Running `pip install -r requirements.txt` allows any developer to instantly recreate the exact environment needed."

### 15. How do you keep the user's API key secure?
**Answer:** "In the sidebar input (`st.text_input`), I set the parameter `type="password"`. This hides the keystrokes behind asterisks securely, preventing shoulder-surfing. Furthermore, I avoided hardcoding my own key directly into the python file, which is a major security risk for developers."

---

## Category 4: General Tech & Enhancements

### 16. What are the limitations of your project?
**Answer:**
1. It relies entirely on an active internet connection to communicate with the cloud API.
2. It suffers from "hallucinations"—where the AI might confidently state false facts, though we reduced this by keeping Temperature low.
3. The API imposes rate limits, so if you ask too many questions too fast, it will throw a Quota Exceeded error.

### 17. How would you upgrade or expand this application in the future?
**Answer:** 
- Integrate RAG (Retrieval-Augmented Generation) so users can upload their own PDF textbooks, and the AI will only answer strictly using the textbook.
- Add a database like SQLite or Firebase to permanently store the student's study plans across different days instead of losing them when the browser closes.
- Implement an authentication system (Login/Register) for personal profiles. 

### 18. What was the biggest challenge you faced during development?
*(Note: Use this if the examiner asks for personal input)*
**Answer:** "The biggest technical challenge was handling state memory. Since Streamlit is inherently stateless and resets on every button click, I initially lost the chat history every time the user pressed 'Send'. Discovering and properly implementing `st.session_state` and mapping those arrays into the format the Gemini API explicitly requires was a complex but rewarding learning experience."
