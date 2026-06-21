# Customer Support Agent 🚚🤖

A modern, directed-graph customer support agent built with the **Google Agent Development Kit (ADK)** and powered by **Gemini 2.5 Flash**. 

This agent classifies incoming user queries to determine if they concern shipping (e.g., tracking, rates, delivery, returns). It then conditionally routes them to either a specialized, playful shipping FAQ agent or a polite decline handler for unrelated topics.

---

## 🏗️ Architecture & Workflow

The agent's logic is structured as a directed graph in [app/agent.py](app/agent.py):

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
*   **Classifier**: Uses a structured Pydantic schema ([ClassificationOutput](app/agent.py#L49-L53)) to guarantee the LLM returns valid category JSON (`"shipping"` or `"unrelated"`).
*   **FAQ Agent**: A playful, enthusiastic agent decorated with emojis that provides details on:
    *   🔍 **Tracking**: Via 10-digit tracking numbers on the website.
    *   🚚 **Rates**: Standard ($5.99), Express ($14.99), Next-Day ($29.99) — with **FREE standard shipping** for orders over $50!
    *   📅 **Delivery**: Monday through Saturday, 8 AM to 8 PM.
    *   📦🔄 **Returns**: Free within 30 days.

---

## 🛠️ Project Structure

*   [app/agent.py](app/agent.py): The main workflow definition (nodes, edges, model, and application container).
*   [app/fast_api_app.py](app/fast_api_app.py): Exposes the agent workflow via FastAPI for local playground rendering and API calls.
*   [test_workflow.py](test_workflow.py): A script to run queries locally in-memory using `InMemoryRunner`.
*   [pyproject.toml](pyproject.toml): Configures project metadata, dependencies (like `google-adk`), dev tools (`pytest`, `ruff`), and ruff configuration.
*   [agents-cli-manifest.yaml](agents-cli-manifest.yaml): Project manifest mapping the CLI toolchain to the directory structure.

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

## 🧠 Reflection & Learnings

This project was built following the Google Developer Codelab [Vibe Coding AI Agents: Managing the Agent Lifecycle with Agents CLI and ADK 2.0](https://codelabs.developers.google.com/agents-cli-adk-lifecycle#9).

### Core Takeaways & Learnings:
*   **Tooling Setup**: Installed the `agents-cli` and configured the domain-specific workflow skills required for local and cloud-based agent iteration.
*   **Scaffolding & Structure**: Bootstrapped a fully structured `customer-support-agent` using standard ADK templates, establishing an organized codebase layout.
*   **ADK 2.0 Graph Workflow**: Explored the design of graph workflows using nodes (both functional `@node` decorated functions and `LlmAgent` instances), routing keys, and a root `Workflow` to orchestrate execution.
*   **Code Quality & Verification**: Used `agents-cli lint` to run automated syntax, import, formatting, and spelling checks to maintain repository hygiene.
*   **Interactive Validation**: Tested the agent behavior in real-time through the web-based development playground and CLI queries (`agents-cli run`), verifying classification and conditional routing.

### What's Next?
Following the agent lifecycle roadmap:
1.  **Evaluation**: The next step is scoring agent responses against a defined test dataset using `agents-cli eval generate` and `agents-cli eval grade` to check for prompt regressions.
2.  **Deployment**: Packaging and deploying the agent to production hosts (like Google Cloud Run or Agent Runtime) with `agents-cli deploy`.
3.  **Observability**: Setting up production observability to stream traces and metrics to Google Cloud Trace and BigQuery.

