"""Adds the facts from other people's pages to demo_output.json as src_* entries, so the accuracy review can check them.
All read on 2026-12-23. OpenAI's pages were read through search results, since they refuse automated browsers."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "demo_output.json"
D = json.loads(P.read_text())
FACTS = {
    "src_chatgpt_free": ("https://chatgpt.com/pricing", "ChatGPT Free, $0: unlimited everyday text chats, subject to abuse guardrails; limited uploads, image creation, voice and deep research. Default model GPT-6 Luna. Go $8 a month, Plus $20 a month, Pro from $100."),
    "src_chatgpt_ads": ("https://help.openai.com/en/articles/20001047", "Ads may appear below ChatGPT's answers on the Free and Go plans. Ads do not influence the answers."),
    "src_chatgpt_think": ("https://help.openai.com/articles/11909943", "On Free and Go, a user can ask ChatGPT to think longer for one message: on the web, Think in the message box; on mobile, Think harder in the + menu."),
    "src_claude_free": ("https://claude.com/pricing", "Claude Free, $0: Claude Sonnet 5.6 by default, usage limits that reset every five hours and a weekly limit, web search, memory, files. Pro $20 a month, or $17 a month paid yearly."),
    "src_claude_ads": ("https://www.anthropic.com/news/claude-is-a-space-to-think", "Claude has no ads."),
    "src_claude_pictures": ("https://support.claude.com (article 9002504)", "Claude does not make photos or illustrations the way image tools do; it can draw with code, such as SVG."),
    "src_hallucinate": ("https://www.cambridgeenglish.org/news/view/hallucinate-is-cambridge-dictionarys-word-of-the-year-2023", "Cambridge Dictionary's word of the year 2023 is hallucinate, with a new meaning: when an artificial intelligence produces false information."),
}
for k, (url, text) in FACTS.items():
    D[k] = {"cmd": f"read on 2026-12-23: {url}", "out": text, "source": url}
P.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
print(len(FACTS), "facts added")
