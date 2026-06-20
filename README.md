# AI Base Project

A production-ready, highly extensible, multi-provider LLM Chat API built with **FastAPI** and **Python 3.10+**. 

This project acts as a unified abstraction layer, allowing developers to route chat requests seamlessly to multiple AI providers (like OpenAI and Google Gemini) without changing their client-side application logic.

---

## 📖 Table of Contents
- [Summary & Vision](#-summary--vision)
- [Architecture](#-architecture)
  - [High-Level Design (HLD)](#high-level-design-hld)
  - [Low-Level Design (LLD)](#low-level-design-lld)
- [Getting Started](#-getting-started)
- [Configuration](#-configuration)
- [API Endpoints](#-api-endpoints)
- [Extensibility (Adding Providers)](#-extensibility-adding-providers)

---

## 🎯 Summary & Vision
The AI landscape moves fast. Relying on a single AI provider natively in your client applications creates vendor lock-in. 

**AI Base Project** solves this by providing a single, standardized REST API for chat completions. It parses incoming standardized requests, routes them to the active handler based on your environment configuration, translates the payload to the specific vendor's SDK requirements, and standardizes the response back to your client.

### Key Features
* **Multi-Provider Support**: Out of the box support for OpenAI (`openai`) and Google Gemini (`google-genai`).
* **Zero-Downtime Provider Swapping**: Switch providers by just changing an environment variable.
* **Production Grade**: Structured JSON logging, Pydantic strict validation, centralized configuration, and native ASGI `async` routing.
* **Extensible "Handler" Pattern**: Drop in new providers (Anthropic, Cohere, local models) in minutes.

---

## 🏗 Architecture

### High-Level Design (HLD)
At a high level, the client sends a standardized request. The API authenticates the payload, injects the configured provider via FastAPI Dependency Injection, and delegates the network execution to the isolated Handler.

```mermaid
graph TD
    Client[Client App / Postman] -->|POST /chat/completions| FastAPI(FastAPI Server)
    
    subgraph AI Base Project
        FastAPI --> DI[Dependency Injection\nget_provider]
        DI --> Router[Chat Router]
        Router --> Registry[Handler Registry]
        Registry -->|If LLM_PROVIDER=openai| OpenAI[OpenAI Handler]
        Registry -->|If LLM_PROVIDER=gemini| Gemini[Gemini Handler]
    end

    OpenAI -->|HTTP via openai| OpenAIServer[(OpenAI API)]
    Gemini -->|HTTP via google.genai| GeminiServer[(Google API)]
```

### Low-Level Design (LLD)
On a lower level, the codebase strictly separates concerns. Config is loaded once, the server wires up the routes, and handlers implement a strict Abstract Base Class (ABC).

```mermaid
classDiagram
    class Settings {
        +String llm_provider
        +String openai_api_key
        +String gemini_api_key
        +get_settings()
    }
    
    class LLMProvider {
        <<Abstract>>
        +String name
        +is_configured() bool
        +chat(messages, model, temperature, max_tokens) ChatResponse
    }
    
    class OpenAIHandler {
        -String _api_key
        +chat(...)
    }
    
    class GeminiHandler {
        -String _api_key
        +chat(...)
    }

    class ChatRouter {
        +chat_completions(payload: ChatRequest)
    }

    LLMProvider <|-- OpenAIHandler
    LLMProvider <|-- GeminiHandler
    Settings --> ChatRouter : Env Config
    ChatRouter --> LLMProvider : Injects active provider
```

---

## 🚀 Getting Started

### 1. Prerequisites
* Python 3.10 or higher
* [uv](https://github.com/astral-sh/uv) (Extremely fast Python package manager)

### 2. Installation
Clone the repository and install the dependencies:
```bash
uv sync
```

### 3. Setup Environment
Create a `.env` file in the root directory (you can copy `.env.example` if it exists) and fill in your keys:

```bash
# Choose your active provider: openai or gemini
LLM_PROVIDER=gemini

# Provider Keys
OPENAI_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
```

### 4. Run the Server
```bash
uvicorn main:app --reload
```
The server will start at `http://localhost:8000`.

---

## ⚙️ Configuration
All configuration is strictly typed and validated at startup using `pydantic-settings` in `app/core/config.py`.

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `LLM_PROVIDER` | The active AI provider (`openai` or `gemini`) | `openai` |
| `HOST` | Server host binding | `0.0.0.0` |
| `PORT` | Server port binding | `8000` |
| `LOG_LEVEL` | Application logging level (`info`, `debug`) | `info` |

---

## 🔌 API Endpoints

FastAPI automatically generates interactive documentation. Visit **`http://localhost:8000/docs`** to test endpoints directly from your browser.

### `POST /chat/completions`
Send a conversation to the active LLM provider.

**Request Payload:**
```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Explain how the internet works."
    }
  ],
  "model": "gemini-2.5-flash",
  "temperature": 0.7,
  "max_tokens": 150
}
```

### `GET /health`
Liveness probe checking if the server is up and whether the active provider's API keys are configured.

### `GET /models`
Lists all supported providers and the recognized models for the currently active provider.

---

## 🧩 Extensibility (Adding Providers)

The project is designed using the **Strategy Pattern**. Adding a new provider (like Anthropic Claude) takes only 3 steps:

1. **Create the Handler**: Create `app/handlers/anthropic_handler.py`.
2. **Implement the Interface**: Inherit from `LLMProvider` (in `base.py`) and implement the `chat()` and `is_configured` methods.
3. **Register it**: Open `app/handlers/registry.py` and add your new handler to the `_REGISTRY` dictionary.

You do **not** need to touch the API routes, server setup, or core business logic!
