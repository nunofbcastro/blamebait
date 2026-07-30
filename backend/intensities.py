"""Níveis de picante do rage bait."""

INTENSITIES = [
    {
        "id": "mild",
        "name": "Suave",
        "description": "Goza mas deixa o ego vivo. Bom para amigos.",
        "instruction": (
            "Picante BAIXO: teasing amigável entre developers. Aponta padrões engraçados "
            "(repos parados, READMEs, green squares) sem humilhar. O alvo pode rir e partilhar."
        ),
    },
    {
        "id": "spicy",
        "name": "Picante",
        "description": "Rage bait clássico: ofensivo o suficiente para replies.",
        "instruction": (
            "Picante MÉDIO: sátira afiada sobre o perfil público. Usa métricas reais como "
            "punchlines. Provoca replies. Só fala de código, commits e repos - nunca da "
            "pessoa fora do GitHub. Evita palavrões e ameaças."
        ),
    },
    {
        "id": "nuclear",
        "name": "Nuclear",
        "description": "Arrasa. Ainda é sátira, mas não há piedade.",
        "instruction": (
            "Picante ALTO: stand-up duro sobre mediocridade de shipping e vanity metrics. "
            "Hipérbole cómica permitida. Continua a ser parody de hábitos de código. "
            "PROIBIDO: ameaças, doxxing, insultos a corpo/identidade, ou qualquer coisa "
            "que não seja humor sobre o GitHub público."
        ),
    },
]

INTENSITIES_BY_ID = {i["id"]: i for i in INTENSITIES}


def list_intensities_public():
    return [
        {
            "id": i["id"],
            "name": i["name"],
            "description": i["description"],
        }
        for i in INTENSITIES
    ]
