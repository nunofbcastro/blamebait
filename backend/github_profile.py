"""Recolhe sinais de uma conta GitHub para alimentar o roast."""

from __future__ import annotations

import os
from collections import Counter
from datetime import datetime, timezone
from typing import Any

import httpx

GITHUB_API = "https://api.github.com"
USER_AGENT = "Blamebait/1.0"


class GitHubError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = (os.getenv("GITHUB_TOKEN") or "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(client: httpx.Client, path: str, params: dict | None = None) -> Any:
    url = f"{GITHUB_API}{path}"
    res = client.get(url, params=params or {})
    if res.status_code == 404:
        raise GitHubError("Conta GitHub não encontrada.", 404)
    if res.status_code == 403:
        raise GitHubError(
            "Rate limit da API GitHub. Define GITHUB_TOKEN no .env para mais quota.",
            429,
        )
    if res.status_code >= 400:
        raise GitHubError(
            f"Erro GitHub ({res.status_code}): {res.text[:200]}",
            502,
        )
    return res.json()


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _days_ago(dt: datetime | None) -> int | None:
    if not dt:
        return None
    now = datetime.now(timezone.utc)
    return max(0, (now - dt).days)


def fetch_github_dossier(username: str) -> dict[str, Any]:
    """Monta um dossiê satírico-ready a partir da API pública."""
    login = username.strip().lstrip("@")
    if not login or "/" in login or " " in login:
        raise GitHubError("Username GitHub inválido.", 400)

    with httpx.Client(headers=_headers(), timeout=25.0) as client:
        user = _get(client, f"/users/{login}")
        if user.get("type") != "User" and user.get("type") != "Organization":
            # Ainda assim processamos
            pass

        repos = _get(
            client,
            f"/users/{login}/repos",
            params={
                "per_page": 100,
                "sort": "updated",
                "direction": "desc",
                "type": "owner",
            },
        )
        events = _get(
            client,
            f"/users/{login}/events/public",
            params={"per_page": 100},
        )

    now = datetime.now(timezone.utc)
    own_repos = [r for r in repos if not r.get("fork")]
    forks = [r for r in repos if r.get("fork")]

    languages = Counter()
    for r in own_repos:
        lang = r.get("language")
        if lang:
            languages[lang] += 1

    starred = sorted(
        own_repos,
        key=lambda r: (r.get("stargazers_count") or 0, r.get("forks_count") or 0),
        reverse=True,
    )
    top_repos = []
    for r in starred[:8]:
        top_repos.append(
            {
                "name": r.get("name"),
                "description": (r.get("description") or "")[:180] or None,
                "language": r.get("language"),
                "stars": r.get("stargazers_count") or 0,
                "forks": r.get("forks_count") or 0,
                "updated_at": r.get("updated_at"),
                "topics": (r.get("topics") or [])[:6],
                "archived": bool(r.get("archived")),
                "has_pages": bool(r.get("has_pages")),
                "size_kb": r.get("size") or 0,
                "open_issues": r.get("open_issues_count") or 0,
            }
        )

    emptyish = [
        r.get("name")
        for r in own_repos
        if (r.get("size") or 0) < 5 and not (r.get("description") or "").strip()
    ][:10]

    stale = []
    for r in own_repos:
        updated = _parse_dt(r.get("pushed_at") or r.get("updated_at"))
        days = _days_ago(updated)
        if days is not None and days > 365:
            stale.append({"name": r.get("name"), "days_since_push": days})
    stale = sorted(stale, key=lambda x: x["days_since_push"], reverse=True)[:8]

    push_events = [e for e in events if e.get("type") == "PushEvent"]
    commit_total = 0
    commit_days: set[str] = set()
    recent_messages: list[str] = []
    for e in push_events:
        payload = e.get("payload") or {}
        commit_total += int(payload.get("size") or 0)
        created = e.get("created_at")
        if created:
            commit_days.add(created[:10])
        for c in (payload.get("commits") or [])[:3]:
            msg = (c.get("message") or "").strip().split("\n")[0]
            if msg and msg not in recent_messages:
                recent_messages.append(msg[:120])
        if len(recent_messages) >= 12:
            break

    event_types = Counter(e.get("type") for e in events if e.get("type"))
    last_event = _parse_dt(events[0]["created_at"]) if events else None
    created_at = _parse_dt(user.get("created_at"))
    account_age_days = _days_ago(created_at)

    # Atividade nos últimos ~30 dias (eventos públicos)
    recent_window = 0
    for e in events:
        dt = _parse_dt(e.get("created_at"))
        if dt and (now - dt).days <= 30:
            recent_window += 1

    total_stars = sum((r.get("stargazers_count") or 0) for r in own_repos)
    total_forks_received = sum((r.get("forks_count") or 0) for r in own_repos)

    dossier = {
        "username": user.get("login") or login,
        "name": user.get("name"),
        "bio": user.get("bio"),
        "company": user.get("company"),
        "location": user.get("location"),
        "blog": user.get("blog") or None,
        "twitter": user.get("twitter_username"),
        "hireable": user.get("hireable"),
        "avatar_url": user.get("avatar_url"),
        "profile_url": user.get("html_url"),
        "type": user.get("type"),
        "created_at": user.get("created_at"),
        "account_age_days": account_age_days,
        "account_age_years": round((account_age_days or 0) / 365.25, 1),
        "public_repos": user.get("public_repos") or 0,
        "public_gists": user.get("public_gists") or 0,
        "followers": user.get("followers") or 0,
        "following": user.get("following") or 0,
        "repos_fetched": len(repos),
        "own_repos": len(own_repos),
        "forked_repos": len(forks),
        "total_stars": total_stars,
        "total_forks_received": total_forks_received,
        "followers_per_star": round(
            (user.get("followers") or 0) / max(total_stars, 1), 2
        ),
        "top_languages": languages.most_common(8),
        "top_repos": top_repos,
        "emptyish_repos": emptyish,
        "stale_repos": stale,
        "recent_activity": {
            "events_last_30d_approx": recent_window,
            "push_events_in_sample": len(push_events),
            "commits_in_push_sample": commit_total,
            "active_days_in_sample": len(commit_days),
            "days_since_last_public_event": _days_ago(last_event),
            "event_type_counts": dict(event_types.most_common(10)),
            "recent_commit_messages": recent_messages[:10],
        },
        "roast_hooks": _build_hooks(
            own_repos=len(own_repos),
            forks=len(forks),
            stars=total_stars,
            followers=user.get("followers") or 0,
            following=user.get("following") or 0,
            languages=languages,
            emptyish=emptyish,
            stale=stale,
            recent_window=recent_window,
            days_idle=_days_ago(last_event),
            bio=user.get("bio"),
            age_years=round((account_age_days or 0) / 365.25, 1),
        ),
    }
    return dossier


def _build_hooks(
    *,
    own_repos: int,
    forks: int,
    stars: int,
    followers: int,
    following: int,
    languages: Counter,
    emptyish: list,
    stale: list,
    recent_window: int,
    days_idle: int | None,
    bio: str | None,
    age_years: float,
) -> list[str]:
    hooks: list[str] = []
    if own_repos == 0:
        hooks.append("zero repos próprios públicos - perfil fantasma")
    if forks > own_repos and own_repos > 0:
        hooks.append("mais forks do que projetos originais")
    if stars == 0 and own_repos > 3:
        hooks.append("vários repos e zero stars - museum of unread READMEs")
    if stars > 0 and followers > stars * 5:
        hooks.append("followers >> stars - influencer sem shipping")
    if following > max(followers * 3, 50):
        hooks.append("follow-spam ratio suspeito")
    if emptyish:
        hooks.append(f"repos vazios/sem descrição: {', '.join(emptyish[:4])}")
    if stale:
        hooks.append(
            f"repos abandonados há anos: {stale[0]['name']} ({stale[0]['days_since_push']} dias)"
        )
    if recent_window == 0:
        hooks.append("sem atividade pública recente nos eventos")
    elif recent_window > 40:
        hooks.append("spam de atividade - vive no GitHub, morre no produto")
    if days_idle is not None and days_idle > 90:
        hooks.append(f"último evento público há {days_idle} dias")
    if languages:
        top_lang, top_n = languages.most_common(1)[0]
        if top_n >= max(3, own_repos // 2):
            hooks.append(f"monocultura {top_lang} ({top_n} repos)")
    if bio and any(w in bio.lower() for w in ("full stack", "10x", "ninja", "rockstar", "ai engineer")):
        hooks.append(f"bio cliché: {bio[:100]}")
    if age_years >= 5 and stars < 10:
        hooks.append(f"{age_years} anos de conta e quase sem stars")
    if not hooks:
        hooks.append("perfil medianamente competente - atacar mediocridade confortável")
    return hooks


def dossier_to_prompt_block(d: dict[str, Any]) -> str:
    """Texto compacto para o prompt do LLM."""
    langs = ", ".join(f"{lang}×{n}" for lang, n in d.get("top_languages") or []) or "n/d"
    repos_lines = []
    for r in d.get("top_repos") or []:
        desc = r.get("description") or "sem descrição"
        topics = ", ".join(r.get("topics") or []) or "-"
        repos_lines.append(
            f"- {r['name']} | ⭐{r['stars']} forks:{r['forks']} | {r.get('language') or '?'} | "
            f"{desc} | topics: {topics} | archived={r['archived']}"
        )
    activity = d.get("recent_activity") or {}
    msgs = activity.get("recent_commit_messages") or []
    hooks = d.get("roast_hooks") or []

    return f"""USERNAME: {d['username']}
NOME: {d.get('name') or 'n/d'}
BIO: {d.get('bio') or 'n/d'}
EMPRESA: {d.get('company') or 'n/d'}
LOCAL: {d.get('location') or 'n/d'}
BLOG: {d.get('blog') or 'n/d'}
CONTA DESDE: {d.get('created_at')} (~{d.get('account_age_years')} anos)
REPOS PÚBLICOS: {d.get('public_repos')} (próprios amostrados: {d.get('own_repos')}, forks: {d.get('forked_repos')})
FOLLOWERS: {d.get('followers')} | FOLLOWING: {d.get('following')}
STARS TOTAIS (repos próprios): {d.get('total_stars')} | FORKS RECEBIDOS: {d.get('total_forks_received')}
LINGUAGENS: {langs}
ATIVIDADE (amostra eventos públicos):
- eventos ~30d: {activity.get('events_last_30d_approx')}
- push events: {activity.get('push_events_in_sample')}
- commits nos pushes: {activity.get('commits_in_push_sample')}
- dias ativos na amostra: {activity.get('active_days_in_sample')}
- dias desde último evento: {activity.get('days_since_last_public_event')}
- tipos de evento: {activity.get('event_type_counts')}
- mensagens de commit recentes: {msgs}
REPOS VAZIOS/SEM DESC: {d.get('emptyish_repos')}
REPOS STALE: {d.get('stale_repos')}
TOP REPOS:
{chr(10).join(repos_lines) or '- nenhum'}
HOOKS PARA O ROAST:
{chr(10).join(f'- {h}' for h in hooks)}
"""
