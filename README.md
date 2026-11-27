# EchoGram AI
### Intelligent Instagram AI Auto-Reply System

> A Python assistant that listens for incoming Instagram text DMs and generates concise, context-aware replies using a local or hosted language model.

Developed by **D4RK D3V1L**

---

# Overview

EchoGram AI is a real-time Instagram assistant built with Python. It combines Instagram realtime events with Large Language Models to create concise, context-aware responses.

Conversation history is persisted locally and included with each prompt. The system supports Ollama and hosted OpenAI-compatible APIs such as Groq, OpenAI, and xAI.

Instagram authentication uses a saved local session. API keys and the application password are read from `.env`; session and conversation files are excluded from Git, but are not encrypted at rest.

---

# Features

- Real-time Instagram Message Listener
- AI replies using Ollama or hosted OpenAI-compatible providers
- Persistent Conversation Memory
- Session Authentication
- Duplicate Message Detection
- User Cache System
- Automatic Username Resolution
- Activity Detection
- Clean Logging System
- Password Protected Application
- Animated Terminal Interface
- Multi-thread Conversation Support
- Editable system instructions in `instructions/system_prompt.txt`
- Configurable AI provider, model, and endpoint
- First-run local setup page for Instagram session and AI settings

Story replies are handled when Instagram delivers them as text DM events. Activity notifications and standalone likes are logged, not replied to as if they were messages. Non-text media is not processed.

---

# Tech Stack

| Technology | Purpose |
|------------|----------|
| Python | Core Backend |
| aiograpi | Instagram API |
| asyncio | Asynchronous Processing |
| Ollama / OpenAI-compatible APIs | AI Response Generation |
| Configured model | Large Language Model |
| Requests | REST Communication |
| Logging | Event Monitoring |
| JSON files | Session and conversation persistence |

---

# Project Architecture

```
Instagram User
        │
        ▼
Instagram Direct Message
        │
        ▼
Realtime Listener (aiograpi)
        │
        ▼
Event Handler
        │
        ▼
Message Validation
        │
        ▼
Conversation Memory
        │
        ▼
Prompt Builder
        │
        ▼
Configured AI Provider
        │
        ▼
AI Response
        │
        ▼
Instagram Reply
```

---

# Working Mechanism

## 1. Application Startup

When EchoGram starts, it performs several initialization steps:

- Displays animated startup banner
- Shows motivational quotes
- Password authentication
- Loads configuration
- Initializes logging system

---

## 2. Authentication

The application first checks for an existing Instagram session.

If available:

```
Load Session
↓

Verify Session

↓

Login Successful
```

Otherwise:

```
Open local EchoGram setup page

↓

Open official Instagram login in a separate tab

↓

Paste SessionID and choose AI provider

↓

Instagram session verified and saved locally
```

This avoids repeated logins. Session settings are stored locally in `instagram_session.json`; protect this file because it contains authentication data.
The setup page never asks for an Instagram password. It runs on `127.0.0.1` and accepts a SessionID only from that local page.

---

## 3. Realtime Connection

After successful authentication:

- Connects to Instagram Realtime API
- Subscribes to Direct Messages
- Subscribes to Activity Events
- Starts continuous event listening

---

## 4. Incoming Message Detection

Whenever someone sends a DM:

```
Incoming Message

↓

Realtime Event

↓

Extract Thread ID

↓

Extract User ID

↓

Extract Message

↓

Validate Event
```

The system ignores:

- Empty messages
- Duplicate messages
- Self messages
- Invalid events

---

## 5. User Resolution

Instagram only provides User IDs.

EchoGram automatically resolves:

```
User ID

↓

Instagram User Info

↓

Username Cache

↓

Readable Username
```

Caching prevents repeated API requests.

---

## 6. Conversation Memory

For every conversation thread, the system stores the latest messages:

```
Thread

↓

Conversation History

↓

Last 16 Messages

↓

Prompt Context
```

This enables contextual conversations instead of isolated responses.

---

## 7. Prompt Engineering

A dynamic prompt is created using:

- Current message
- Previous conversation
- Username
- Personality instructions
- Emotional context

This ensures replies remain consistent and human-like.

---

## 8. AI Response Generation

The system prompt, conversation history, and incoming message are sent to the configured provider using the OpenAI chat-completions format:

```
Provider: Ollama, Groq, OpenAI, xAI, or another compatible endpoint
Model: configured with ECOGRAM_AI_MODEL
```

The AI generates:

- Natural
- Context-aware
- Emotional
- Short conversational replies

---

## 9. Reply Delivery

```
Generated Response

↓

Instagram API

↓

Direct Message Sent

↓

Conversation Saved
```

---

# System Flow

```
Start Application
        │
        ▼
Password Verification
        │
        ▼
Load Instagram Session
        │
        ▼
Realtime Connection
        │
        ▼
Wait for Message
        │
        ▼
Receive Event
        │
        ▼
Validate Message
        │
        ▼
Load Conversation
        │
        ▼
Generate AI Prompt
        │
        ▼
Configured AI Provider
        │
        ▼
Generate Response
        │
        ▼
Send Reply
        │
        ▼
Update Conversation Memory
        │
        ▼
Continue Listening
```

---

# Security Features

- Password Protected Startup
- Secrets configured outside source code
- Duplicate Event Prevention
- Filtered Logging
- User Cache Protection
- Session Validation
- Controlled API Requests

---

# Logging

The application records:

- Login and connection status
- Message handling errors
- AI provider and API errors

Message contents and generated replies are not written to the log. Logs are stored locally in `heart_instagram.log`.

---

# AI Provider Configuration

On first startup, EchoGram asks you to create and confirm an application password, then saves it in `.env`. On first Instagram login, the local setup page lets you choose an AI provider, model, endpoint, and API key. Settings are saved in `.env`; never commit it. The default is Ollama at `http://localhost:11434/v1` with model `llama3.2`.

Supported provider values are `ollama`, `groq`, `openai`, `xai`, and `openai-compatible`. For the last option, set its base URL, model, and API key yourself. Edit `instructions/system_prompt.txt` to customize the assistant's instructions.

Conversation memory is stored in `data/conversations.json` and keeps the latest 16 messages per thread. It is local plaintext data; delete that file to clear stored conversations.

---

# AI Capabilities

The integrated language model can:

- Understand conversation history
- Maintain context
- Detect emotional tone
- Reply naturally
- Mix English and Hindi conversationally
- Avoid repetitive responses
- Follow the editable system instructions

---

# Future Improvements

- Voice Message Support
- Image Understanding
- Multi-account Management
- Dashboard Interface
- Sentiment Analytics
- Database-backed Memory
- Cloud Deployment
- Plugin Architecture
- Multi-platform Messaging
- Web Control Panel

---

# Disclaimer

This project is intended for educational, research, and automation learning purposes. Users are responsible for complying with Instagram's Terms of Service and API policies.

---

# Author

**D4RK D3V1L**

AI Developer • Python Developer • Automation Engineer • Cybersecurity Enthusiast

---

## License

MIT License
