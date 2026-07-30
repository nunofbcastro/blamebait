"""Estilos de rage bait / roast para o output."""

STYLES = [
    {
        "id": "twitter",
        "name": "X / Twitter dunk",
        "short": "Dunk",
        "description": "Hot take curto, citável, feito para replies furiosos.",
        "accent": "#ff2d1a",
        "instruction": (
            "Escreve um dunk no estilo X/Twitter: 1 a 3 tweets curtos (podes numerar 1/3). "
            "Punchline afiada, sem hashtags spam, sem emojis em excesso (máx. 1). "
            "Tom de timeline: confiante, sarcástico, partilhável."
        ),
    },
    {
        "id": "linkedin",
        "name": "LinkedIn passivo-agressivo",
        "short": "LinkedIn",
        "description": "Humblebrag invertido: parece profissional, é ironia pura.",
        "accent": "#0a66c2",
        "instruction": (
            "Escreve um post LinkedIn irónico: gancho 'inspirador', corpo com jargão "
            "corporativo que na verdade goza com o perfil de código, fecho com hashtags "
            "irónicas. Code-switching PT/EN natural. Parágrafos curtos."
        ),
    },
    {
        "id": "reddit",
        "name": "Reddit roast",
        "short": "Reddit",
        "description": "Tom de r/programmingcirclejerk com factos do perfil.",
        "accent": "#ff4500",
        "instruction": (
            "Escreve um post estilo Reddit circlejerk: título + corpo. Tom de programadores "
            "cansados a gozar com green squares, README vazio e forks sem alma. Irónico."
        ),
    },
    {
        "id": "hn",
        "name": "Hacker News snark",
        "short": "HN",
        "description": "Comentário HN: condescendente, técnico, afiado.",
        "accent": "#ff6600",
        "instruction": (
            "Escreve um comentário estilo Hacker News: frio, pedante, 'technically correct'. "
            "Menciona stack, commit hygiene e se o projeto 'resolve um problema real'. Sem emojis."
        ),
    },
    {
        "id": "discord",
        "name": "Discord callout",
        "short": "Discord",
        "description": "Mensagem de servidor: informal e específica.",
        "accent": "#5865f2",
        "instruction": (
            "Escreve uma mensagem Discord informal, com backticks para nomes de repos, "
            "tom de amigo developer a gozar. Curto e precisíssimo."
        ),
    },
    {
        "id": "obituary",
        "name": "Obituário de carreira",
        "short": "Obituário",
        "description": "Despedida satírica a uma carreira open-source adormecida.",
        "accent": "#2a2a2a",
        "instruction": (
            "Escreve uma 'despedida cómica' a uma carreira open-source adormecida: tom "
            "solene falso, métricas do dossiê (repos, commits, stars). É parody de "
            "inatividade em projetos - sem violência, sem morte real, sem funeral literal."
        ),
    },
]

STYLES_BY_ID = {s["id"]: s for s in STYLES}


def list_styles_public():
    return [
        {
            "id": s["id"],
            "name": s["name"],
            "short": s["short"],
            "description": s["description"],
            "accent": s["accent"],
        }
        for s in STYLES
    ]
