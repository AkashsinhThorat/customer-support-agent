# Customer Support Agent 🚚🤖

A modern, directed-graph customer support agent built with the **Google Agent Development Kit (ADK)** and powered by **Gemini 2.5 Flash**. 

This agent classifies incoming user queries to determine if they concern shipping (e.g., tracking, rates, delivery, returns). It then conditionally routes them to either a specialized, playful shipping FAQ agent or a polite decline handler for unrelated topics.

---

## 🏗️ Architecture & Workflow

The agent's logic is structured as a directed graph in [app/agent.py](file:///c:/Users/akash/customer-support-agent/app/agent.py):

```
       [START]
          │
    [save_query] (Functional Node: Extracts and saves the user query in state)
          │
     [classifier] (Agent Node: Categorizes the query as 'shipping' or 'unrelated')
          │
    [route_query] (Functional Node: Processes classification & sets routing key)
          │
    ┌─────┴────────────────────────────────┐
    ▼ (shipping)                           ▼ (unrelated)
[faq_agent] (Agent Node)            [decline_query] (Functional Node)
    │                                      │
    └─────────────────┬────────────────────┘
                      ▼
                    [END]
```

### Key Components

*   **Model Config**: Uses the `gemini-2.5-flash` model with HTTP retry policies.
*   **Classifier**: Uses a structured Pydantic schema ([ClassificationOutput](file:///c:/Users/akash/customer-support-agent/app/agent.py#L49-L53)) to guarantee the LLM returns valid category JSON (`"shipping"` or `"unrelated"`).
*   **FAQ Agent**: A playful, enthusiastic agent decorated with emojis that provides details on:
    *   🔍 **Tracking**: Via 10-digit tracking numbers on the website.
    *   🚚 **Rates**: Standard ($5.99), Express ($14.99), Next-Day ($29.99) — with **FREE standard shipping** for orders over $50!
    *   📅 **Delivery**: Monday through Saturday, 8 AM to 8 PM.
    *   📦🔄 **Returns**: Free within 30 days.

---

## 🛠️ Project Structure

*   [app/agent.py](file:///c:/Users/akash/customer-support-agent/app/agent.py): The main workflow definition (nodes, edges, model, and application container).
*   [app/fast_api_app.py](file:///c:/Users/akash/customer-support-agent/app/fast_api_app.py): Exposes the agent workflow via FastAPI for local playground rendering and API calls.
*   [test_workflow.py](file:///c:/Users/akash/customer-support-agent/test_workflow.py): A script to run queries locally in-memory using `InMemoryRunner`.
*   [pyproject.toml](file:///c:/Users/akash/customer-support-agent/pyproject.toml): Configures project metadata, dependencies (like `google-adk`), dev tools (`pytest`, `ruff`), and ruff configuration.
*   [agents-cli-manifest.yaml](file:///c:/Users/akash/customer-support-agent/agents-cli-manifest.yaml): Project manifest mapping the CLI toolchain to the directory structure.

---

## 🚀 Getting Started

### Prerequisites

Ensure you have the following installed:
1. **uv**: Fast Python packaging tool ([Install Guide](https://docs.astral.sh/uv/getting-started/installation/)).
2. **agents-cli**: Google Agent Development Lifecycle toolchain.
   ```bash
   uv tool install google-agents-cli
   ```
3. **Google Cloud SDK**: Authenticated with application credentials.
   ```bash
   gcloud auth application-default login
   ```

### 1. Installation

Install all python dependencies into a local virtual environment:
```bash
agents-cli install
```

### 2. Verify Code Quality

Run linting, formatting, spelling, and type checking:
```bash
agents-cli lint
```

### 3. Launch the Playground

Start the interactive developer interface:
```bash
agents-cli playground --port 8081
```
Open [http://127.0.0.1:8081/dev-ui/?app=app](http://127.0.0.1:8081/dev-ui/?app=app) in your browser to test the agent visually.

### 4. Query from the Command Line

Run a single-turn query against the running playground server:
```bash
agents-cli run --url http://127.0.0.1:8081 --mode adk "How long does standard shipping take?"
```

---

## 📦 How to Push to GitHub

To push this project to your GitHub account:

1. Create a new empty repository on [GitHub](https://github.com/new) (do **not** initialize it with a README, license, or gitignore since they are already present in this folder).
2. Initialize git locally, commit files, and push:
   ```bash
   # Initialize local git repository
   git init

   # Stage all files
   git add .

   # Commit files
   git commit -m "Initial commit: customer support agent with ADK and Gemini"

   # Rename branch to main
   git branch -M main

   # Add your GitHub remote URL (replace with your actual repository URL)
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git

   # Push to GitHub
   git push -u origin main
   ```
