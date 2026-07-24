"""
crew.py
-------
Defines the 3-agent CrewAI pipeline described in the project spec:

1. Content Creator Agent  -> adapts a raw idea into per-platform content
2. Compliance & Quality Agent -> reviews for errors and policy issues
3. Publisher Agent -> formats the final payload ready for the
   Human-in-the-Loop approval step (actual API calls happen only
   after a human clicks "Approve" in the UI — see api_clients/).
"""
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI
from utils.env_loader import settings

PLATFORMS = ["facebook", "instagram", "tiktok", "youtube"]


def _get_llm():
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        temperature=0.7,
    )


def build_agents():
    llm = _get_llm()

    content_creator = Agent(
        role="Content Creator Agent",
        goal=(
            "Take a raw content idea/script and adapt it into platform-native "
            "content for Facebook, Instagram, TikTok, and YouTube Shorts."
        ),
        backstory=(
            "An expert social media copywriter who understands the tone, "
            "length, hashtag conventions, and format each platform rewards."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=False,
    )

    compliance_agent = Agent(
        role="Compliance & Quality Agent",
        goal=(
            "Review generated content for spelling/grammar errors, banned "
            "words, misleading claims, and platform policy risks. Flag or "
            "fix issues before anything reaches a human reviewer."
        ),
        backstory=(
            "A meticulous editor and platform-policy specialist who has "
            "memorized the community guidelines of every major network."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=False,
    )

    publisher_agent = Agent(
        role="Publisher Agent",
        goal=(
            "Package the approved content per platform into the exact "
            "structured fields (caption, hashtags, title, description) "
            "needed for the publishing APIs."
        ),
        backstory=(
            "A meticulous operations agent who prepares final, ready-to-send "
            "payloads and never sends anything without explicit human approval."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=False,
    )

    return content_creator, compliance_agent, publisher_agent


def run_content_pipeline(raw_idea: str, target_platforms: list[str]) -> str:
    """
    Runs the 3-agent crew sequentially on a raw idea and returns the final,
    review-ready content package as text. This output is shown to a human
    in the Streamlit UI for Approve / Edit / Reject — it is NEVER auto-published.
    """
    content_creator, compliance_agent, publisher_agent = build_agents()
    platforms_str = ", ".join(target_platforms)

    creation_task = Task(
        description=(
            f"Raw idea/script from the user:\n---\n{raw_idea}\n---\n\n"
            f"Adapt this idea into tailored content for each of these "
            f"platforms: {platforms_str}. For Facebook write an engaging "
            f"post. For Instagram write a caption + hashtags. For TikTok "
            f"write a short punchy script/caption. For YouTube write a "
            f"Shorts title + description. Clearly label each platform's "
            f"section."
        ),
        expected_output=(
            "A clearly sectioned draft, one section per requested platform, "
            "each labeled with a markdown heading (## Facebook, ## Instagram, etc.)."
        ),
        agent=content_creator,
    )

    compliance_task = Task(
        description=(
            "Review the draft content produced by the Content Creator Agent. "
            "Fix grammar/spelling issues, remove any misleading or unverifiable "
            "claims, and flag anything that could violate platform community "
            "guidelines (hate speech, medical/financial claims, banned words). "
            "Return the corrected content in the same per-platform sectioned format, "
            "plus a short '## Compliance Notes' section listing anything a human "
            "reviewer should double-check."
        ),
        expected_output=(
            "The corrected, sectioned content plus a Compliance Notes section."
        ),
        agent=compliance_agent,
        context=[creation_task],
    )

    publishing_task = Task(
        description=(
            "Take the compliance-approved content and format it into the exact "
            "fields needed to publish: for Facebook -> 'message'; for Instagram -> "
            "'caption'; for TikTok -> 'caption'; for YouTube -> 'title' and "
            "'description'. Present this as a final structured summary ready "
            "for a human manager to click Approve, Edit, or Reject. Do not "
            "invent image/video URLs or call any external API."
        ),
        expected_output=(
            "A final structured, per-platform field-by-field summary ready for "
            "human review, with a '## Ready for Human Approval' heading at the top."
        ),
        agent=publisher_agent,
        context=[compliance_task],
    )

    crew = Crew(
        agents=[content_creator, compliance_agent, publisher_agent],
        tasks=[creation_task, compliance_task, publishing_task],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff()
    return str(result)
