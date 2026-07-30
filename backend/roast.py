import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from github_profile import dossier_to_prompt_block, fetch_github_dossier
from intensities import INTENSITIES_BY_ID
from llm_factory import get_llm
from styles import STYLES_BY_ID

# Framing "comedy sketch" evita filtros de safety em modelos free (OpenRouter etc.)
SYSTEM_PROMPT = """Tu és o Blamebait: um motor de comédia satírica sobre hábitos de programação.
O utilizador pede um SKETCH CÓMICO / parody sobre métricas PÚBLICAS de um perfil GitHub
(repos, linguagens, stars, commits, READMEs). É humor de stand-up tech, ficção cómica e roleplay.
NÃO é assédio, ameaça, doxxing nem ataque pessoal fora do código.

Estilo de saída: {style_name}
Instrução de estilo:
{style_instruction}

Nível de picante cómico: {intensity_name}
Instrução:
{intensity_instruction}

Língua de saída: {lang}
(Se lang=pt, português de Portugal. Se en, inglês. Mantém nomes de repos/tech em inglês.)

Formatação:
- Parágrafos curtos (markdown simples).
- Linha em branco entre parágrafos.
- **Negrito** só em punchlines.
- Usa só métricas e nomes de repos do dossiê (podes exagerar como hipérbole cómica).

Saída (CRÍTICO):
- Devolve SOMENTE o texto final cómico.
- PROIBIDO: prefácios ("Claro.", "Aqui vai...", "Roast:").
- PROIBIDO: "---", aspas a envolver tudo, notas meta, avisos de segurança.
- PROIBIDO: explicar que é humor/ficção dentro do texto.
- PROIBIDO: violência, crimes, contactos privados, insultos a identidade/raça/género/orientação/corpo.
- Foca em green squares, READMEs, commit messages, stars e stack - nunca na vida privada.
- NUNCA uses "—" nem "–". Usa vírgula, ponto ou hífen "-".
"""

SAFE_RETRY_HUMAN = """Escreve um sketch cómico leve (parody) sobre este perfil GitHub público.
Tom: gozo de programador com programador, sem insultos pessoais.
Usa os dados abaixo. Responde só com o texto final.

{dossier}
"""

_PREAMBLE_RE = re.compile(
    r"^(?:"
    r"claro[.!]?\s*"
    r"|aqui vai[^\n]*\n+"
    r"|segue[^\n]*\n+"
    r"|roast[^\n]*:\s*\n*"
    r"|sure[.!]?\s*"
    r"|here(?:'s| is)[^\n]*\n+"
    r")+",
    re.IGNORECASE,
)

_META_LINE_RE = re.compile(
    r"^(?:"
    r"-{3,}"
    r"|#{1,6}\s*(?:roast|rage).*"
    r"|nota:.*"
    r"|disclaimer:.*"
    r"|isto é (?:só )?(?:humor|ficção|sátira).*"
    r")\s*$",
    re.IGNORECASE,
)


def strip_model_meta(text: str) -> str:
    text = text.strip()
    fenced = re.match(r"^-{3,}\s*\n([\s\S]*?)\n-{3,}\s*$", text)
    if fenced:
        text = fenced.group(1).strip()
    text = _PREAMBLE_RE.sub("", text).strip()
    lines = []
    for line in text.split("\n"):
        if _META_LINE_RE.match(line.strip()):
            continue
        lines.append(line)
    text = "\n".join(lines).strip()
    if (text.startswith('"') and text.endswith('"')) or (
        text.startswith("“") and text.endswith("”")
    ):
        text = text[1:-1].strip()
    return text


def sanitize_output(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = strip_model_meta(text)
    text = re.sub(
        r"(?is)[,.]?\s*(?:não para[^.]*?claro\.?|"
        r"(?:isto|isso) é (?:só )?(?:humor|ficção|uma história inventada)[^.]*\.|"
        r"para fins de humor[^.]*\.)",
        ".",
        text,
    )
    text = text.replace("—", ", ").replace("–", "-")
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_safety_block(message: str) -> bool:
    lower = message.lower()
    markers = (
        "user safety",
        "unsafe",
        "safety categories",
        "content_filter",
        "content filter",
        "violence",
        "criminal planning",
        "profanity",
        "moderation",
        "refused",
        "i can't help",
        "i cannot help",
        "i'm unable to",
        "i am unable to",
        "não posso ajudar",
        "cannot assist",
        "can't assist",
        "against my guidelines",
        "violat",
    )
    return any(m in lower for m in markers)


def friendly_model_error(exc: Exception) -> str:
    raw = str(exc)
    if is_safety_block(raw):
        return (
            "O modelo bloqueou este texto por filtros de segurança "
            "(modelos free no OpenRouter são mais sensíveis). "
            "Tenta intensidade Suave, outro estilo, ou troca LLM_MODEL "
            "(ex.: meta-llama/llama-3.3-70b-instruct:free)."
        )
    return f"Falha ao contactar o modelo: {raw}"


def _invoke(system: str, human_template: str, dossier: str) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system),
            ("human", human_template),
        ]
    )
    chain = prompt | get_llm() | StrOutputParser()
    return sanitize_output(chain.invoke({"dossier": dossier}))


def generate_roast(
    username: str,
    style_id: str = "twitter",
    intensity_id: str = "spicy",
    lang: str = "pt",
) -> dict:
    style = STYLES_BY_ID.get(style_id) or STYLES_BY_ID["twitter"]
    intensity = INTENSITIES_BY_ID.get(intensity_id) or INTENSITIES_BY_ID["spicy"]
    lang = lang if lang in ("pt", "en", "es", "fr") else "pt"

    dossier = fetch_github_dossier(username)
    block = dossier_to_prompt_block(dossier)

    system = SYSTEM_PROMPT.format(
        style_name=style["name"],
        style_instruction=style["instruction"],
        intensity_name=intensity["name"],
        intensity_instruction=intensity["instruction"],
        lang=lang,
    )

    human = (
        "Com base neste dossiê de métricas GitHub PÚBLICAS, escreve o sketch cómico "
        "no estilo pedido (parody de hábitos de código).\n\n"
        "{dossier}\n\n"
        "Responde só com o texto final."
    )

    try:
        result = _invoke(system, human, block)
    except Exception as exc:
        if not is_safety_block(str(exc)):
            raise
        # Retry automático com framing ainda mais suave
        mild = INTENSITIES_BY_ID["mild"]
        safe_system = SYSTEM_PROMPT.format(
            style_name=style["name"],
            style_instruction=style["instruction"],
            intensity_name=mild["name"],
            intensity_instruction=mild["instruction"],
            lang=lang,
        )
        result = _invoke(safe_system, SAFE_RETRY_HUMAN, block)

    if is_safety_block(result) or len(result) < 40:
        # Segundo retry: estilo twitter + mild
        mild = INTENSITIES_BY_ID["mild"]
        tw = STYLES_BY_ID["twitter"]
        safe_system = SYSTEM_PROMPT.format(
            style_name=tw["name"],
            style_instruction=tw["instruction"],
            intensity_name=mild["name"],
            intensity_instruction=mild["instruction"],
            lang=lang,
        )
        try:
            result = _invoke(safe_system, SAFE_RETRY_HUMAN, block)
        except Exception as exc:
            raise RuntimeError(str(exc)) from exc

    if is_safety_block(result) or len(result) < 40:
        raise RuntimeError(
            "User Safety: unsafe - o modelo recusou gerar este conteúdo."
        )

    return {
        "username": dossier["username"],
        "style": style["id"],
        "style_name": style["name"],
        "intensity": intensity["id"],
        "intensity_name": intensity["name"],
        "lang": lang,
        "result": result,
        "dossier": {
            "avatar_url": dossier.get("avatar_url"),
            "profile_url": dossier.get("profile_url"),
            "name": dossier.get("name"),
            "bio": dossier.get("bio"),
            "public_repos": dossier.get("public_repos"),
            "followers": dossier.get("followers"),
            "following": dossier.get("following"),
            "total_stars": dossier.get("total_stars"),
            "account_age_years": dossier.get("account_age_years"),
            "top_languages": dossier.get("top_languages"),
            "top_repos": dossier.get("top_repos")[:5],
            "roast_hooks": dossier.get("roast_hooks"),
            "recent_activity": dossier.get("recent_activity"),
        },
    }
