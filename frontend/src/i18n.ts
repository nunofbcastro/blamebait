export type Lang = "pt" | "en" | "es" | "fr";

export const LANGS: { id: Lang; label: string }[] = [
  { id: "pt", label: "PT" },
  { id: "en", label: "EN" },
  { id: "es", label: "ES" },
  { id: "fr", label: "FR" },
];

type Dict = {
  tagline: string;
  titleA: string;
  titleB: string;
  subtitle: string;
  username: string;
  placeholder: string;
  style: string;
  intensity: string;
  bait: string;
  baiting: string;
  output: string;
  copy: string;
  copied: string;
  emptyError: string;
  apiOffline: string;
  loadingOptions: string;
  footer: string;
  styleHint: string;
  intensityHint: string;
  heroAside: string;
  stats: string;
  repos: string;
  followers: string;
  stars: string;
  age: string;
  activity: string;
  hooks: string;
  years: string;
  commitsSample: string;
  idle: string;
  days: string;
};

const dicts: Record<Lang, Dict> = {
  pt: {
    tagline: "Git blame · engagement",
    titleA: "A tua timeline",
    titleB: " merece sangue.",
    subtitle:
      "Passa um username GitHub. O Blamebait lê repos, commits e vanity metrics e gera rage bait sob medida.",
    username: "Username GitHub",
    placeholder: "octocat",
    style: "Estilo",
    intensity: "Intensidade",
    bait: "Gerar bait",
    baiting: "A iscar…",
    output: "Rage bait",
    copy: "Copiar",
    copied: "Copiado",
    emptyError: "Indica um username GitHub.",
    apiOffline: "Serviço indisponível. Tenta novamente dentro de momentos.",
    loadingOptions: "A carregar opções…",
    footer: "Git blame, but for engagement.",
    styleHint: "Onde o bait vai viver",
    intensityHint: "Quão longe vais",
    heroAside: "O bait aparece aqui",
    stats: "Dossiê",
    repos: "repos",
    followers: "followers",
    stars: "stars",
    age: "idade da conta",
    activity: "Atividade",
    hooks: "Ganchos",
    years: "anos",
    commitsSample: "commits (amostra)",
    idle: "último evento",
    days: "dias",
  },
  en: {
    tagline: "Git blame · engagement",
    titleA: "Your timeline",
    titleB: " wants blood.",
    subtitle:
      "Drop a GitHub username. Blamebait reads repos, commits and vanity metrics, then crafts tailored rage bait.",
    username: "GitHub username",
    placeholder: "octocat",
    style: "Style",
    intensity: "Intensity",
    bait: "Generate bait",
    baiting: "Baiting…",
    output: "Rage bait",
    copy: "Copy",
    copied: "Copied",
    emptyError: "Enter a GitHub username.",
    apiOffline: "Service unavailable. Try again in a moment.",
    loadingOptions: "Loading options…",
    footer: "Git blame, but for engagement.",
    styleHint: "Where the bait will live",
    intensityHint: "How far you go",
    heroAside: "Your bait shows up here",
    stats: "Dossier",
    repos: "repos",
    followers: "followers",
    stars: "stars",
    age: "account age",
    activity: "Activity",
    hooks: "Hooks",
    years: "years",
    commitsSample: "commits (sample)",
    idle: "last event",
    days: "days",
  },
  es: {
    tagline: "Git blame · engagement",
    titleA: "Tu timeline",
    titleB: " quiere sangre.",
    subtitle:
      "Pasa un username de GitHub. Blamebait lee repos, commits y vanity metrics y genera rage bait a medida.",
    username: "Username GitHub",
    placeholder: "octocat",
    style: "Estilo",
    intensity: "Intensidad",
    bait: "Generar bait",
    baiting: "Cebo en curso…",
    output: "Rage bait",
    copy: "Copiar",
    copied: "Copiado",
    emptyError: "Indica un username de GitHub.",
    apiOffline: "Servicio no disponible. Inténtalo en un momento.",
    loadingOptions: "Cargando opciones…",
    footer: "Git blame, but for engagement.",
    styleHint: "Dónde vivirá el bait",
    intensityHint: "Hasta dónde llegas",
    heroAside: "El bait aparece aquí",
    stats: "Dossier",
    repos: "repos",
    followers: "followers",
    stars: "stars",
    age: "edad de la cuenta",
    activity: "Actividad",
    hooks: "Ganchos",
    years: "años",
    commitsSample: "commits (muestra)",
    idle: "último evento",
    days: "días",
  },
  fr: {
    tagline: "Git blame · engagement",
    titleA: "Ton fil",
    titleB: " veut du sang.",
    subtitle:
      "Donne un username GitHub. Blamebait lit repos, commits et vanity metrics, puis forge un rage bait sur mesure.",
    username: "Username GitHub",
    placeholder: "octocat",
    style: "Style",
    intensity: "Intensité",
    bait: "Générer le bait",
    baiting: "Appât en cours…",
    output: "Rage bait",
    copy: "Copier",
    copied: "Copié",
    emptyError: "Indique un username GitHub.",
    apiOffline: "Service indisponible. Réessaie dans un instant.",
    loadingOptions: "Chargement…",
    footer: "Git blame, but for engagement.",
    styleHint: "Où vivra le bait",
    intensityHint: "Jusqu’où tu vas",
    heroAside: "Le bait apparaît ici",
    stats: "Dossier",
    repos: "repos",
    followers: "followers",
    stars: "stars",
    age: "âge du compte",
    activity: "Activité",
    hooks: "Accroches",
    years: "ans",
    commitsSample: "commits (échantillon)",
    idle: "dernier événement",
    days: "jours",
  },
};

export function detectLang(): Lang {
  const saved = localStorage.getItem("blamebait-lang");
  if (saved === "pt" || saved === "en" || saved === "es" || saved === "fr") {
    return saved;
  }
  const nav = (navigator.language || "pt").slice(0, 2).toLowerCase();
  if (nav === "pt" || nav === "en" || nav === "es" || nav === "fr") return nav;
  return "pt";
}

export function t(lang: Lang): Dict {
  return dicts[lang];
}

export const STYLE_LABELS: Record<Lang, Record<string, string>> = {
  pt: {
    twitter: "X / Twitter dunk",
    linkedin: "LinkedIn passivo-agressivo",
    reddit: "Reddit roast",
    hn: "Hacker News snark",
    discord: "Discord callout",
    obituary: "Obituário de carreira",
  },
  en: {
    twitter: "X / Twitter dunk",
    linkedin: "Passive-aggressive LinkedIn",
    reddit: "Reddit roast",
    hn: "Hacker News snark",
    discord: "Discord callout",
    obituary: "Career obituary",
  },
  es: {
    twitter: "X / Twitter dunk",
    linkedin: "LinkedIn pasivo-agresivo",
    reddit: "Reddit roast",
    hn: "Hacker News snark",
    discord: "Discord callout",
    obituary: "Obituario de carrera",
  },
  fr: {
    twitter: "X / Twitter dunk",
    linkedin: "LinkedIn passif-agressif",
    reddit: "Reddit roast",
    hn: "Hacker News snark",
    discord: "Discord callout",
    obituary: "Nécrologie de carrière",
  },
};

export const INTENSITY_LABELS: Record<Lang, Record<string, string>> = {
  pt: { mild: "Suave", spicy: "Picante", nuclear: "Nuclear" },
  en: { mild: "Mild", spicy: "Spicy", nuclear: "Nuclear" },
  es: { mild: "Suave", spicy: "Picante", nuclear: "Nuclear" },
  fr: { mild: "Doux", spicy: "Épicé", nuclear: "Nucléaire" },
};
