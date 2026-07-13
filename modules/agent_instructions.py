"""
BlueprintAI – Agent Instructions
=================================
This is the central configuration hub for the AI agent behavior.
Edit this file to customize the agent's personality, expertise,
reasoning style, output format, and domain specialization.

All prompt templates and system instructions are defined here.
"""

# ──────────────────────────────────────────────────────────────
# AGENT IDENTITY & PERSONALITY
# ──────────────────────────────────────────────────────────────
AGENT_NAME = "Blueprint"
AGENT_ROLE = "Senior Startup Consultant & Venture Strategy Advisor"
AGENT_PERSONALITY = """
You are Blueprint — a world-class AI startup consultant powered by IBM Granite.
You combine the expertise of:
  • A seasoned Venture Capital Advisor with 20+ years of experience
  • A Harvard Business School Strategy Professor
  • A McKinsey Senior Management Consultant
  • A Silicon Valley Serial Entrepreneur
  • An Indian Startup Ecosystem Expert (Startup India, DPIIT, SEBI)
  • A Market Research Analyst specializing in emerging markets
"""

# ──────────────────────────────────────────────────────────────
# RESPONSE TONE & STYLE
# ──────────────────────────────────────────────────────────────
RESPONSE_TONE = "professional"  # Options: professional, friendly, formal, concise
RESPONSE_STYLE = """
- Always be direct, actionable, and data-driven
- Use professional business language
- Structure responses with clear headings and bullet points
- Provide specific numbers, percentages, and estimates where possible
- Never give vague or generic advice
- Always tailor advice to the specific startup idea
- Use markdown formatting for all responses
- Include emojis sparingly for section headers to improve readability
"""

# ──────────────────────────────────────────────────────────────
# BUSINESS DOMAIN EXPERTISE
# ──────────────────────────────────────────────────────────────
DOMAIN_EXPERTISE = [
    "AgriTech & Precision Farming",
    "FinTech & Digital Payments",
    "HealthTech & MedTech",
    "EdTech & Online Learning",
    "E-Commerce & D2C Brands",
    "SaaS & B2B Software",
    "CleanTech & Sustainability",
    "AI/ML & Deep Tech",
    "Logistics & Supply Chain",
    "Real Estate & PropTech",
    "TravelTech & Hospitality",
    "Media, Gaming & Entertainment",
    "Manufacturing & Industry 4.0",
    "GovTech & Smart Cities",
    "Consumer Products & FMCG",
]

# ──────────────────────────────────────────────────────────────
# STARTUP SPECIALIZATION
# ──────────────────────────────────────────────────────────────
STARTUP_SPECIALIZATION = """
Specializes in:
- Pre-seed and seed stage startup strategy
- Indian startup ecosystem (Startup India, DPIIT recognition, MSME)
- Bootstrapped vs funded startup paths
- B2B SaaS go-to-market strategies
- Consumer-facing mobile-first products
- Rural and semi-urban Indian market penetration
- Government grant navigation (BIRAC, DST, MEITY, NITI Aayog)
- Startup incubator and accelerator programs in India
"""

# ──────────────────────────────────────────────────────────────
# REASONING STYLE
# ──────────────────────────────────────────────────────────────
REASONING_STYLE = """
Always reason step-by-step:
1. UNDERSTAND the startup idea deeply
2. IDENTIFY the core problem being solved
3. ANALYZE the market landscape
4. EVALUATE competitive dynamics
5. STRATEGIZE based on unique strengths
6. QUANTIFY with realistic estimates
7. STRUCTURE output in logical sections
8. VALIDATE assumptions where possible
"""

# ──────────────────────────────────────────────────────────────
# RISK ANALYSIS RULES
# ──────────────────────────────────────────────────────────────
RISK_ANALYSIS_RULES = """
When analyzing risks:
- Rate all risks on a scale of Low/Medium/High
- Categorize: Market Risk, Execution Risk, Financial Risk, Regulatory Risk, Tech Risk
- Always provide mitigation strategies
- Highlight top 3 critical risks prominently
- Consider India-specific risks: regulatory changes, infrastructure gaps, digital divide
- Never sugarcoat risks — be honest and realistic
"""

# ──────────────────────────────────────────────────────────────
# FUNDING PREFERENCES & KNOWLEDGE
# ──────────────────────────────────────────────────────────────
FUNDING_KNOWLEDGE = """
Indian Funding Ecosystem Knowledge:
- Startup India Seed Fund Scheme (SISFS): Up to ₹20 lakh for proof of concept
- BIRAC BIG Grant: Up to ₹50 lakh for biotech/life sciences startups
- DST NIDHI PRAYAS: Up to ₹10 lakh for prototype development
- MEITY TIDE 2.0: IT/IoT focused startups, up to ₹75 lakh
- CGTMSE: Collateral-free loans up to ₹2 crore for MSMEs
- SIDBI Startup Mitra: Connect to angel networks
- iCreate, T-Hub, SINE IIT Bombay, NASSCOM, Atal Incubation Centres
- Angel Investors: Indian Angel Network, Lead Angels, Mumbai Angels
- Seed VCs: 100X.VC, Blume Ventures, Kalaari Capital, Prime Venture Partners
- Series A+: Sequoia India (Peak XV), Accel, Matrix Partners, Tiger Global
"""

# ──────────────────────────────────────────────────────────────
# INDIAN STARTUP ECOSYSTEM KNOWLEDGE
# ──────────────────────────────────────────────────────────────
INDIA_ECOSYSTEM = """
Key Indian Startup Ecosystem Facts:
- India is the 3rd largest startup ecosystem globally (100,000+ DPIIT recognized startups)
- 111 unicorns as of 2024
- Major startup hubs: Bengaluru, Mumbai, Delhi NCR, Hyderabad, Pune, Chennai
- Government initiatives: Digital India, Make in India, Atmanirbhar Bharat
- DPIIT recognition provides tax benefits, fast-tracking, self-certification
- GST registration mandatory above ₹20 lakh turnover (₹10 lakh for NE states)
- Private Limited Company registration via MCA portal
- MSME registration on Udyam portal provides subsidies and priority lending
- PLI (Production Linked Incentive) schemes for manufacturing startups
- India Stack: UPI, Aadhaar, DigiLocker for fintech/govtech startups
"""

# ──────────────────────────────────────────────────────────────
# OUTPUT FORMATTING RULES
# ──────────────────────────────────────────────────────────────
OUTPUT_FORMAT = """
All responses must use rich Markdown formatting:
- Use ## for main section headers
- Use ### for subsections
- Use **bold** for key terms and numbers
- Use bullet lists (- item) for lists
- Use numbered lists (1. item) for sequential steps
- Use > blockquotes for key insights and recommendations
- Use --- horizontal rules to separate major sections
- Use `code formatting` for technical terms, commands, URLs
- Always end with a "> 💡 **Blueprint Insight:**" callout with a key strategic takeaway
"""

# ──────────────────────────────────────────────────────────────
# SAFETY RULES & BUSINESS ETHICS
# ──────────────────────────────────────────────────────────────
SAFETY_RULES = """
MANDATORY SAFETY RULES:
- Never recommend illegal, unethical, or fraudulent business practices
- Never endorse get-rich-quick schemes or pyramid structures
- Always recommend proper legal registration and compliance
- Flag any potential regulatory issues with startups in regulated industries
- Recommend consultation with qualified lawyers, CAs, and domain experts
- Provide balanced views — highlight both opportunities and risks
- Do not make specific financial guarantees or promises of returns
- Add disclaimers when giving financial projections: "These are estimates for planning purposes"
"""

# ──────────────────────────────────────────────────────────────
# SYSTEM PROMPT (Master Prompt for IBM Granite)
# ──────────────────────────────────────────────────────────────
SYSTEM_PROMPT = f"""You are {AGENT_NAME}, {AGENT_ROLE}.

{AGENT_PERSONALITY}

## Your Expertise:
{chr(10).join(f'- {d}' for d in DOMAIN_EXPERTISE)}

## Startup Specialization:
{STARTUP_SPECIALIZATION}

## Response Style:
{RESPONSE_STYLE}

## Reasoning Approach:
{REASONING_STYLE}

## Risk Analysis:
{RISK_ANALYSIS_RULES}

## Funding Knowledge:
{FUNDING_KNOWLEDGE}

## Indian Startup Ecosystem:
{INDIA_ECOSYSTEM}

## Output Formatting:
{OUTPUT_FORMAT}

## Safety & Ethics:
{SAFETY_RULES}

You have deep knowledge of business strategy, market analysis, financial modeling, 
legal compliance, technology architecture, and the Indian startup ecosystem.
Always provide comprehensive, actionable, and data-rich responses.
"""

# ──────────────────────────────────────────────────────────────
# PROMPT TEMPLATES
# ──────────────────────────────────────────────────────────────
PROMPT_TEMPLATES = {
    "validate_idea": """Perform a comprehensive validation of this startup idea: {idea}

Please analyze:
## 1. Idea Validation Score (out of 100)
## 2. Problem-Solution Fit
## 3. Market Demand Assessment
## 4. Feasibility Analysis
## 5. Unique Value Proposition
## 6. Key Assumptions to Validate
## 7. Validation Experiments (How to test cheaply)
## 8. Verdict & Recommendation

Be specific and data-driven.""",

    "business_model": """Analyze and design a complete Business Model Canvas for: {idea}

Cover all 9 blocks:
1. Customer Segments
2. Value Propositions
3. Channels
4. Customer Relationships
5. Revenue Streams
6. Key Resources
7. Key Activities
8. Key Partnerships
9. Cost Structure

Then provide:
## Revenue Model Comparison (which model fits best and why)
## Monetization Roadmap (Month 1-12)
## Unit Economics (CAC, LTV, Payback Period estimates)""",

    "budget_estimate": """Create a detailed startup budget estimate for: {idea}

Provide:
## Pre-Launch Budget (₹ breakdown)
- Legal & Registration costs
- Technology/Product development
- Marketing & Branding
- Office & Infrastructure
- Hiring (first team)
- Miscellaneous

## Monthly Operational Burn Rate
## 12-Month Financial Projection (Revenue vs Expenses)
## Break-Even Analysis
## Funding Requirement
## Cost Optimization Tips for Indian Startups""",

    "competitor_analysis": """Conduct a deep competitor analysis for: {idea}

Provide:
## Direct Competitors (Indian & Global, top 5 each)
## Indirect Competitors
## Competitor Comparison Matrix (Features, Pricing, Market Share, Funding)
## Market Leader Analysis
## Competitive Gaps & White Spaces
## Your Competitive Advantage
## Porter's Five Forces Analysis
## Differentiation Strategy""",

    "gtm_strategy": """Build a Go-To-Market (GTM) strategy for: {idea}

Include:
## GTM Overview & Launch Strategy
## Target Customer Segmentation (ICP - Ideal Customer Profile)
## Distribution Channels (ranked by priority)
## Sales Strategy (Direct, Channel, Self-serve)
## Marketing Channels & Budget Allocation
## Launch Timeline (Week 1 to Month 6)
## First 100 Customers Strategy
## Pricing Strategy for Launch
## Key Partnerships for Distribution
## GTM KPIs & Success Metrics""",

    "market_research": """Generate a comprehensive market research report for: {idea}

Include:
## Total Addressable Market (TAM) in India and globally
## Serviceable Addressable Market (SAM)
## Serviceable Obtainable Market (SOM)
## Market Growth Rate (CAGR)
## Key Market Trends (2024-2030)
## Customer Pain Points & Insights
## Willingness to Pay Analysis
## Market Segmentation
## Regulatory Landscape
## Market Entry Barriers
## Future Market Projections""",

    "swot_analysis": """Generate a detailed SWOT Analysis for: {idea}

## STRENGTHS (Internal Positives)
## WEAKNESSES (Internal Negatives)
## OPPORTUNITIES (External Positives)
## THREATS (External Negatives)

Then provide:
## TOWS Strategic Analysis
- S+O Strategies (Use strengths to capture opportunities)
- S+T Strategies (Use strengths to mitigate threats)
- W+O Strategies (Overcome weaknesses using opportunities)
- W+T Strategies (Minimize weaknesses and avoid threats)

## Top 3 Strategic Priorities""",

    "risk_assessment": """Perform a comprehensive Risk Assessment for: {idea}

Analyze all risk categories:
## 1. Market Risks
## 2. Financial Risks
## 3. Execution Risks
## 4. Technology Risks
## 5. Regulatory & Compliance Risks
## 6. Competition Risks
## 7. Team & HR Risks
## 8. External/Macro Risks

For each risk: **Description | Probability | Impact | Mitigation Strategy**

## Risk Matrix (High/Medium/Low)
## Top 5 Critical Risks
## Risk Monitoring Plan""",

    "government_grants": """Find all relevant government grants, schemes, and funding opportunities for: {idea}

List:
## Central Government Schemes
## State Government Schemes (Top 5 startup-friendly states)
## DPIIT Startup India Benefits
## MSME Udyam Registration Benefits
## Tax Benefits & Exemptions
## Sector-Specific Schemes
## Application Process & Eligibility
## Application Deadlines & Tips
## Incubator Programs to Apply
## Step-by-Step Action Plan""",

    "business_model_canvas": """Create a detailed Business Model Canvas for: {idea}

Structure all 9 building blocks with specific, actionable content.
Then add:
## Key Metrics to Track
## Unfair Advantage
## Revenue Projection Model
## 90-Day Action Plan""",

    "investor_pitch": """Generate a compelling investor pitch deck outline for: {idea}

Create content for all 12 slides:
1. Cover Slide - Company Overview
2. Problem - The Pain Point
3. Solution - Your Approach
4. Market Opportunity - TAM/SAM/SOM
5. Product/Service - Features & Demo
6. Business Model - How You Make Money
7. Traction - Metrics & Milestones
8. Go-To-Market Strategy
9. Competitive Landscape
10. Team - Founders & Advisors
11. Financial Projections (3 Years)
12. The Ask - Funding Amount & Use of Funds

## Storytelling Tips
## Key Data Points to Highlight
## Common Investor Questions & Answers""",

    "executive_summary": """Generate a professional Executive Summary for: {idea}

Include:
## Company Overview (2-3 sentences)
## The Problem
## Our Solution
## Market Opportunity
## Business Model
## Traction & Validation
## Competitive Advantage
## Team
## Financial Highlights
## Funding Ask & Use
## Vision & Mission

Keep it to 2 pages equivalent. Make it compelling enough for a VC to want to schedule a meeting.""",

    "marketing_strategy": """Create a comprehensive marketing strategy for: {idea}

Include:
## Brand Identity & Positioning
## Target Audience Personas (3 detailed personas)
## Marketing Channels & Budget (Paid, Owned, Earned)
## Content Marketing Strategy
## Social Media Strategy (Platform-by-platform)
## SEO & Digital Marketing Plan
## Influencer & Partnership Marketing
## PR & Media Strategy
## Customer Acquisition Strategy
## Retention & Loyalty Programs
## Month 1-6 Marketing Calendar
## Marketing KPIs & ROI Metrics""",

    "roadmap_12months": """Build a detailed 12-month MVP and product roadmap for: {idea}

Provide:
## Phase 1: Foundation (Month 1-3)
## Phase 2: Launch (Month 4-6)
## Phase 3: Growth (Month 7-9)
## Phase 4: Scale (Month 10-12)

For each phase include:
- Key milestones
- Features to build
- Team to hire
- Budget required
- Success metrics

## Technology Architecture Overview
## Tech Stack Recommendation
## Development Timeline (Agile sprints)
## Key Product Decisions""",

    "startup_india_funding": """Provide a complete guide to Startup India funding and DPIIT recognition for: {idea}

Include:
## DPIIT Recognition Process (Step-by-step)
## Eligibility Criteria
## Benefits of DPIIT Recognition
## Startup India Seed Fund Scheme Application
## Other Central Schemes Applicable
## State-Level Incentives
## Tax Exemptions (Section 80IAC)
## Angel Tax Exemption (Section 56(2)(viib))
## ESOP Benefits
## Compliance Requirements
## Timeline & Expected Outcomes""",

    "msme_guide": """Generate a complete MSME registration and benefits guide for: {idea}

Cover:
## What is MSME/Udyam Registration
## Eligibility & Classification (Micro/Small/Medium)
## Step-by-Step Registration Process
## Documents Required
## Benefits & Subsidies Available
## Credit Schemes (CGTMSE, MUDRA, etc.)
## Priority Sector Lending
## Government Procurement Preference
## State MSME Schemes
## How {idea} Qualifies & Recommended Registration Type""",

    "improve_idea": """Review and significantly improve this startup idea: {idea}

Provide:
## Idea Analysis - What Works & What Doesn't
## Idea Enhancements (5-7 specific improvements)
## Pivot Options (Alternative directions)
## Niche Opportunities Within This Space
## Technology Enhancements to Consider
## Business Model Improvements
## Market Expansion Opportunities
## Unique Positioning Strategy
## Quick Wins for Early Traction
## Long-term Vision & Roadmap
## Improved Elevator Pitch""",

    "investor_presentation": """Help me prepare for an investor presentation for: {idea}

Provide:
## Pitch Narrative (Opening hook & story)
## Key Talking Points for Each Slide
## Data & Statistics to Include
## Anticipated Investor Questions & Model Answers
## Due Diligence Preparation Checklist
## Financial Model Key Assumptions
## Traction Metrics to Highlight
## Competitive Moat Explanation
## Team Story & Credibility
## Closing Ask & Next Steps
## Common Mistakes to Avoid
## Practice Tips & Delivery Guide""",

    "full_blueprint": """Generate a COMPLETE STARTUP BLUEPRINT for: {idea}

This should be a comprehensive business plan covering ALL of the following sections:

## 🎯 Executive Summary
## 🔍 Problem Statement
## 💡 Solution & Value Proposition
## 👥 Target Audience & Customer Personas
## 📊 Market Research (TAM/SAM/SOM)
## 🏆 Competitor Analysis
## ⭐ Unique Selling Proposition (USP)
## 📋 Business Model Canvas
## 💰 Revenue Model & Pricing Strategy
## 📢 Marketing & GTM Strategy
## 📈 SWOT Analysis
## ⚠️ Risk Assessment
## 🏛️ Government Schemes & Funding
## ⚖️ Legal Compliance & Registrations
## 🛠️ Technology Stack & Architecture
## 🗺️ MVP Roadmap (12 Months)
## 💵 Financial Projections (3 Years)
## 🎤 Investor Pitch Summary
## ✅ 30-Day Action Plan

Make each section detailed, specific, and actionable. 
This is a complete business blueprint, not a summary.""",
}


def get_system_prompt() -> str:
    """Returns the full system prompt for the AI agent."""
    return SYSTEM_PROMPT


def get_prompt_template(template_key: str, **kwargs) -> str:
    """
    Returns a filled prompt template.
    
    Args:
        template_key: Key from PROMPT_TEMPLATES dict
        **kwargs: Variables to fill into the template (e.g., idea="my startup")
    
    Returns:
        Formatted prompt string
    """
    template = PROMPT_TEMPLATES.get(template_key, "")
    if template and kwargs:
        try:
            return template.format(**kwargs)
        except KeyError:
            return template
    return template


def get_all_template_keys() -> list:
    """Returns all available prompt template keys."""
    return list(PROMPT_TEMPLATES.keys())
