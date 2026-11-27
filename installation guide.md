# Installation Guide

Thank you for choosing **EchoGram AI**.

This guide will help you install, configure, and run the application correctly. Please follow each step in order.

---

# Prerequisites

Before installing EchoGram AI, make sure your system meets the following requirements.

| Requirement | Details |
|------------|---------|
| Operating System | Windows 10/11 (Recommended) |
| Python | Version 3.10 or later |
| Internet Connection | Required |
| Instagram Account | Required |
| Ollama or hosted AI API key | Hosted providers only |

---

# Step 1 — Download the Project

Download the latest release from GitHub.

```bash
git clone https://github.com/D3V1L96/EchoGram-AI.git

cd EchoGram-AI
```

Or download the ZIP file and extract it.

---

# Step 2 — Create a Virtual Environment (Recommended)

Windows

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

# Step 3 — Install Required Packages

Install all required dependencies.

```bash
pip install -r requirement.txt
```

Wait until the installation completes successfully.

---

# Step 4 — Configure the AI Provider

Copy `.env.example` to `.env`. The default configuration uses Ollama locally; install Ollama and run `ollama pull llama3.2` first. For a hosted provider, set the provider name, model, base URL, and API key in `.env`. Example for Groq:

```dotenv
ECOGRAM_AI_PROVIDER=groq
ECOGRAM_AI_MODEL=llama-3.3-70b-versatile
ECOGRAM_AI_BASE_URL=https://api.groq.com/openai/v1
ECOGRAM_AI_API_KEY=your-provider-api-key
```

For OpenAI, use `ECOGRAM_AI_PROVIDER=openai`; for xAI, use `ECOGRAM_AI_PROVIDER=xai`. To use another OpenAI-compatible endpoint, choose `openai-compatible` and provide its base URL and model. Never commit `.env`.

---

# Step 5 — Set an Application Password

On first startup, EchoGram securely prompts you to create and confirm a local application password, then saves it to `.env`. On later runs, enter that password when prompted.

If you already have a `.env`, keep it private and do not commit it.

---

# Step 6 — Start EchoGram AI

Run the application.

```bash
python ecogram.py
```

---

# Step 7 — Authenticate Your Instagram Account

The first time you run EchoGram AI:

1. EchoGram opens a local setup page in your browser.
2. Use **Open official Instagram login** to sign in on instagram.com; EchoGram never asks for your Instagram password.
3. Paste your **SessionID** into the local setup page.
4. Choose Ollama or a hosted AI provider and enter its model/API settings.
5. EchoGram verifies the session and saves the configuration locally.

You only need to do this once unless your Instagram session expires.

---

# Successful Installation

If everything is configured correctly, you should see:

- Application banner
- Password prompt
- Session loaded successfully
- Connected to Instagram
- Selected AI provider and model
- "Listening..." message

The application is now ready to automatically respond to incoming Instagram messages.

---

# Updating the Application

To update EchoGram AI:

```bash
git pull

pip install -r requirement.txt
```

---

# Common Issues

## Missing Python Package

```bash
pip install <package_name>
```

Example:

```bash
pip install aiograpi
```

---

## Invalid API Key

Verify that:

- The provider name, model, base URL, and API key are correct.
- The API key is active (hosted providers only).
- Your internet connection is working.

---

## Instagram Login Failed

Delete the saved session file:

```
instagram_session.json
```

Restart the application and authenticate again.

---

## Session Expired

Remove the existing session file:

```
instagram_session.json
```

Launch the application again and enter a new SessionID.

---

# Security Recommendations

- Never share your AI provider API key.
- Never upload `.env` or `instagram_session.json` to GitHub.
- Keep your application password private.
- Regularly update your dependencies.
- Conversation history is local plaintext in `data/conversations.json`; protect or delete it if it contains sensitive information.
- The Instagram SessionID is account access like a password. The setup page accepts it only on localhost, but the session file and `.env` are plaintext; protect the device and never share either file.

---

# Need Help?

If you encounter any issues:

1. Verify that all installation steps were completed.
2. Check the application log for errors.
3. Ensure your API key and SessionID are valid.
4. Open an issue on the GitHub repository if the problem persists.

---

## Developer

**D4RK D3V1L**

GitHub: https://github.com/D3V1L96

Thank you for using **EchoGram AI**. Your support and feedback help improve the project.
