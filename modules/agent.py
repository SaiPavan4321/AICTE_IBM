"""
BlueprintAI – Agentic AI Core
================================
This module implements the Agentic AI logic.
The agent reasons step-by-step before producing structured startup blueprints.
It orchestrates prompt selection, context management, and multi-step analysis.
"""
import json
import logging
import re
from typing import Generator, Optional

from modules.agent_instructions import (
    PROMPT_TEMPLATES,
    get_system_prompt,
    get_prompt_template,
)
from modules.watsonx_client import watsonx

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────
# PROMPT CARD DEFINITIONS (shown on chat page)
# ──────────────────────────────────────────────────────────────
PROMPT_CARDS = [
    {
        "icon": "🚀",
        "title": "Validate My Startup Idea",
        "description": "Get a comprehensive validation score and feasibility assessment",
        "template_key": "validate_idea",
        "color": "gradient-blue",
    },
    {
        "icon": "📊",
        "title": "Analyze My Business Model",
        "description": "Complete Business Model Canvas with revenue analysis",
        "template_key": "business_model",
        "color": "gradient-purple",
    },
    {
        "icon": "💰",
        "title": "Estimate Startup Budget",
        "description": "Detailed cost breakdown and financial projections",
        "template_key": "budget_estimate",
        "color": "gradient-green",
    },
    {
        "icon": "🏆",
        "title": "Find My Competitors",
        "description": "Deep competitive analysis with Porter's Five Forces",
        "template_key": "competitor_analysis",
        "color": "gradient-orange",
    },
    {
        "icon": "🎯",
        "title": "Build Go-To-Market Strategy",
        "description": "Complete GTM plan with launch timeline and channels",
        "template_key": "gtm_strategy",
        "color": "gradient-red",
    },
    {
        "icon": "📈",
        "title": "Market Research Report",
        "description": "TAM/SAM/SOM analysis with market trends and insights",
        "template_key": "market_research",
        "color": "gradient-teal",
    },
    {
        "icon": "🧠",
        "title": "Generate SWOT Analysis",
        "description": "SWOT + TOWS strategic analysis with priorities",
        "template_key": "swot_analysis",
        "color": "gradient-indigo",
    },
    {
        "icon": "⚠️",
        "title": "Identify Business Risks",
        "description": "Risk matrix with probability, impact, and mitigation",
        "template_key": "risk_assessment",
        "color": "gradient-yellow",
    },
    {
        "icon": "🏛️",
        "title": "Find Government Grants",
        "description": "Startup India, MSME, DPIIT schemes and application guide",
        "template_key": "government_grants",
        "color": "gradient-saffron",
    },
    {
        "icon": "💼",
        "title": "Create Business Model Canvas",
        "description": "All 9 BMC building blocks with key metrics",
        "template_key": "business_model_canvas",
        "color": "gradient-pink",
    },
    {
        "icon": "📝",
        "title": "Generate Investor Pitch",
        "description": "12-slide deck outline with storytelling and Q&A prep",
        "template_key": "investor_pitch",
        "color": "gradient-cyan",
    },
    {
        "icon": "📄",
        "title": "Generate Executive Summary",
        "description": "VC-ready 2-page executive summary",
        "template_key": "executive_summary",
        "color": "gradient-lime",
    },
    {
        "icon": "📢",
        "title": "Create Marketing Strategy",
        "description": "Full marketing plan with channel strategy and KPIs",
        "template_key": "marketing_strategy",
        "color": "gradient-violet",
    },
    {
        "icon": "🗺️",
        "title": "Build 12-Month Roadmap",
        "description": "MVP roadmap with milestones, team, and budget phases",
        "template_key": "roadmap_12months",
        "color": "gradient-slate",
    },
    {
        "icon": "🌱",
        "title": "Startup India Funding",
        "description": "DPIIT recognition, SISFS, tax benefits step-by-step",
        "template_key": "startup_india_funding",
        "color": "gradient-emerald",
    },
    {
        "icon": "🇮🇳",
        "title": "MSME Registration Guide",
        "description": "Complete Udyam registration guide with all benefits",
        "template_key": "msme_guide",
        "color": "gradient-tricolor",
    },
    {
        "icon": "💡",
        "title": "Improve My Startup Idea",
        "description": "AI-powered idea enhancement with pivot suggestions",
        "template_key": "improve_idea",
        "color": "gradient-amber",
    },
    {
        "icon": "🎤",
        "title": "Prepare Investor Presentation",
        "description": "Pitch preparation with Q&A, traction metrics and story",
        "template_key": "investor_presentation",
        "color": "gradient-rose",
    },
]


class StartupAgent:
    """
    Agentic AI that analyzes startup ideas and generates structured blueprints.
    Supports multi-turn conversation with context memory.
    """

    def __init__(self):
        self.system_prompt = get_system_prompt()

    def process_message(self, user_message: str, conversation_history: list) -> Generator[str, None, None]:
        """
        Process a user message and stream the AI response.
        Propagates RuntimeError from watsonx_client — never swallows errors.

        Yields:
            Text chunks of the AI response
        """
        enriched_prompt = self._build_contextual_prompt(user_message, conversation_history)
        logger.info("Agent stream  prompt_chars=%d", len(enriched_prompt))
        # Raises RuntimeError on any watsonx failure — caught by app.py SSE route
        yield from watsonx.generate_stream(
            prompt=enriched_prompt,
            system_prompt=self.system_prompt,
        )

    def process_message_sync(self, user_message: str, conversation_history: list) -> str:
        """
        Process a user message and return the complete AI response.
        Propagates RuntimeError from watsonx_client — never swallows errors.

        Returns:
            Complete AI response string
        """
        enriched_prompt = self._build_contextual_prompt(user_message, conversation_history)
        logger.info("Agent sync  prompt_chars=%d", len(enriched_prompt))
        # Raises RuntimeError on any watsonx failure — caught by app.py route
        return watsonx.generate(
            prompt=enriched_prompt,
            system_prompt=self.system_prompt,
        )

    def _build_contextual_prompt(self, user_message: str, conversation_history: list) -> str:
        """
        Build an enriched prompt that includes recent conversation context.
        """
        if not conversation_history:
            return user_message

        # Include last 6 turns of conversation for context
        recent = conversation_history[-6:] if len(conversation_history) > 6 else conversation_history
        context_parts = []
        for turn in recent:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            if role == "user":
                context_parts.append(f"User: {content}")
            else:
                # Truncate long assistant responses in context
                truncated = content[:500] + "..." if len(content) > 500 else content
                context_parts.append(f"Assistant: {truncated}")

        context = "\n".join(context_parts)
        return f"Previous conversation context:\n{context}\n\nCurrent question: {user_message}"

    def generate_full_blueprint(self, idea: str) -> Generator[str, None, None]:
        """
        Generate a complete startup blueprint for the given idea.
        Uses the full_blueprint prompt template.
        """
        prompt = get_prompt_template("full_blueprint", idea=idea)
        yield from watsonx.generate_stream(
            prompt=prompt,
            system_prompt=self.system_prompt,
        )

    def extract_startup_metadata(self, idea: str) -> dict:
        """
        Extract structured JSON metadata from a startup idea for the dashboard.

        Calls the Granite model and parses the JSON response.
        Returns a fallback dict only when JSON parsing fails (not when the
        model call itself fails — that exception propagates to the caller).
        """
        metadata_prompt = (
            f'Analyze this startup idea: "{idea}"\n\n'
            "Return ONLY a single valid JSON object with NO markdown fences, "
            "NO explanation text, and NO extra keys. Use this exact structure:\n"
            '{\n'
            '  "startup_name": "suggested company name",\n'
            '  "industry": "industry sector",\n'
            '  "target_audience": "primary customers",\n'
            '  "revenue_model": "main revenue model",\n'
            '  "startup_score": 72,\n'
            '  "innovation_score": 68,\n'
            '  "market_potential": 80,\n'
            '  "investment_readiness": 45,\n'
            '  "risk_level": "Medium",\n'
            '  "estimated_budget_inr": "50-75 Lakhs",\n'
            '  "estimated_roi_percent": 180,\n'
            '  "funding_stage": "Pre-Seed",\n'
            '  "timeline_months": 18,\n'
            '  "market_size_crore": 2500,\n'
            '  "competitors_count": 12,\n'
            '  "key_tags": ["AI", "B2B", "India"]\n'
            "}"
        )

        # Let RuntimeError from watsonx propagate — the API route handles it.
        response = watsonx.generate(
            prompt=metadata_prompt,
            system_prompt=(
                "You are a business analyst. "
                "Output only a valid JSON object — no prose, no markdown fences."
            ),
        )

        logger.debug("Metadata raw response: %s", response[:400])

        # Strip optional markdown fences the model may still emit
        cleaned = re.sub(r"```(?:json)?|```", "", response).strip()

        # Try to extract the JSON object even if there is surrounding text
        json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                logger.info("Metadata parsed OK: %s", list(data.keys()))
                return data
            except json.JSONDecodeError as exc:
                logger.warning("Metadata JSON decode failed: %s — raw: %s", exc, cleaned[:200])

        # JSON parsing failed (model gave malformed output) — return sensible defaults
        # so the dashboard still renders, but log the issue clearly.
        logger.warning(
            "Could not parse metadata JSON from Granite response. "
            "Returning defaults. Raw response: %s", response[:300]
        )
        return {
            "startup_name": "Your Startup",
            "industry": "Technology",
            "target_audience": "B2B & B2C",
            "revenue_model": "SaaS / Subscription",
            "startup_score": 72,
            "innovation_score": 68,
            "market_potential": 80,
            "investment_readiness": 45,
            "risk_level": "Medium",
            "estimated_budget_inr": "50-75 Lakhs",
            "estimated_roi_percent": 180,
            "funding_stage": "Pre-Seed",
            "timeline_months": 18,
            "market_size_crore": 2500,
            "competitors_count": 12,
            "key_tags": ["Tech", "Startup", "Innovation"],
        }


# Singleton agent instance
agent = StartupAgent()
