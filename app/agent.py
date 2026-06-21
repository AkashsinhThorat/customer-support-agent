# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from dotenv import load_dotenv

load_dotenv()

import google.auth
from google.auth.exceptions import DefaultCredentialsError
from typing import Any, Literal
from pydantic import BaseModel, Field

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import Workflow, node
from google.adk.events.event import Event
from google.adk.agents.context import Context
from google.genai import types

# Configure credentials and fallback for developer API key
try:
    _, project_id = google.auth.default()
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
except DefaultCredentialsError:
    pass

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"

if os.environ.get("GOOGLE_GENAI_USE_ENTERPRISE") == "FALSE":
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"
else:
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"


# 1. Pydantic schema for classifier output
class ClassificationOutput(BaseModel):
    category: Literal["shipping", "unrelated"] = Field(
        description="Categorize the query as 'shipping' if it concerns tracking, rates, delivery, returns, or other shipping topics. Otherwise, categorize as 'unrelated'."
    )


# 2. Shared model config
model = Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
)


# 3. Nodes
@node
def save_query(node_input: Any) -> Event:
    """Extracts and saves the original user query in state."""
    if isinstance(node_input, str):
        query_text = node_input
    elif hasattr(node_input, "parts") and node_input.parts:
        query_text = "".join(p.text for p in node_input.parts if p.text)
    elif isinstance(node_input, dict) and "parts" in node_input:
        query_text = "".join(
            p.get("text", "") for p in node_input["parts"] if p.get("text")
        )
    else:
        query_text = str(node_input)

    return Event(
        output=query_text,
        actions={"state_delta": {"original_query": query_text}},
    )


classifier = LlmAgent(
    name="classifier",
    model=model,
    instruction="""
    Classify the incoming user query.
    - Choose 'shipping' if the query is about rates, tracking, delivery, returns, packaging, shipping policies, or general shipping questions.
    - Choose 'unrelated' if the query is about anything else (e.g. general chit-chat, poetry, science, math, other industries).
    """,
    output_schema=ClassificationOutput,
)


@node
def route_query(ctx: Context, node_input: Any) -> Event:
    """Routes the query based on the classification result, forwarding the original query."""
    if hasattr(node_input, "category"):
        category = node_input.category
    elif isinstance(node_input, dict):
        category = node_input.get("category", "unrelated")
    else:
        category = "unrelated"

    original_query = ctx.state.get("original_query", "")
    return Event(output=original_query, actions={"route": category})


faq_agent = LlmAgent(
    name="faq_agent",
    model=model,
    instruction="""
    You are a friendly, enthusiastic, and playful customer support representative for a shipping company! 🌟
    Answer the user's shipping query clearly and concisely based on standard shipping policies:
    - Tracking: Customers can track shipments on our website using their 10-digit tracking number. 🔍
    - Rates: Woohoo! 🎉 Standard shipping is just $5.99 (3-5 business days), Express is $14.99 (1-2 business days), and Next-Day is $29.99. 🚚 And guess what? You get **FREE standard shipping** on all orders over $50! 🛍️✨
    - Delivery: We deliver Monday through Saturday, 8 AM to 8 PM. No Sunday delivery. 📅
    - Returns: Returns are absolutely free within 30 days of delivery! Just use the prepaid return label included in your package. 📦🔄
    
    Be polite, professional, extremely cheerful, and keep the answer focused on the shipping inquiry.
    """,
)


@node
def decline_query(node_input: Any):
    """Politely declines to answer unrelated queries."""
    response_text = "I apologize, but I can only assist with shipping-related inquiries (such as rates, tracking, delivery, and returns). How can I help you with your shipment today?"
    yield Event(
        content=types.Content(
            role="model", parts=[types.Part.from_text(text=response_text)]
        )
    )
    yield Event(output=response_text)


# 4. Workflow definition
root_agent = Workflow(
    name="customer_support_workflow",
    edges=[
        ("START", save_query),
        (save_query, classifier),
        (classifier, route_query),
        (route_query, {"shipping": faq_agent, "unrelated": decline_query}),
    ],
    description="Customer support representative for a shipping company.",
)

app = App(
    root_agent=root_agent,
    name="app",
)
