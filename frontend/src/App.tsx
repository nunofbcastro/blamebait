import { useEffect, useState } from "react";
import Markdown from "react-markdown";
import {
  fetchIntensities,
  fetchStyles,
  roastUsername,
  type Intensity,
  type ProfilePreview,
  type Style,
} from "./api";
import {
  INTENSITY_LABELS,
  LANGS,
  STYLE_LABELS,
  detectLang,
  t,
  type Lang,
} from "./i18n";
import "./App.css";

export default function App() {
  const [lang, setLang] = useState<Lang>(() => detectLang());
  const [styles, setStyles] = useState<Style[]>([]);
  const [intensities, setIntensities] = useState<Intensity[]>([]);
  const [styleId, setStyleId] = useState("twitter");
  const [intensityId, setIntensityId] = useState("spicy");
  const [username, setUsername] = useState("");
  const [output, setOutput] = useState("");
  const [dossier, setDossier] = useState<ProfilePreview | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);

  const i = t(lang);
  const activeStyle = styles.find((s) => s.id === styleId);

  useEffect(() => {
    localStorage.setItem("blamebait-lang", lang);
    document.documentElement.lang = lang;
  }, [lang]);

  useEffect(() => {
    Promise.all([fetchStyles(), fetchIntensities()])
      .then(([s, intens]) => {
        setStyles(s.styles);
        setIntensities(intens.intensities);
        if (s.styles.length && !s.styles.find((x) => x.id === styleId)) {
          setStyleId(s.styles[0].id);
        }
        if (
          intens.intensities.length &&
          !intens.intensities.find((x) => x.id === intensityId)
        ) {
          setIntensityId(intens.intensities[0].id);
        }
        setApiError(null);
      })
      .catch(() => setApiError(i.apiOffline));
  }, []);

  useEffect(() => {
    if (apiError) setApiError(i.apiOffline);
  }, [lang]);

  async function handleBait() {
    const u = username.trim().replace(/^@/, "");
    if (!u) {
      setError(i.emptyError);
      return;
    }
    setLoading(true);
    setError(null);
    setCopied(false);
    try {
      const res = await roastUsername(u, styleId, intensityId, lang);
      setOutput(res.result);
      setDossier(res.dossier);
      setUsername(res.username);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    } finally {
      setLoading(false);
    }
  }

  async function handleCopy() {
    if (!output) return;
    await navigator.clipboard.writeText(output);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  const ready = styles.length > 0 && intensities.length > 0;
  const activity = dossier?.recent_activity;

  return (
    <div className="shell">
      <header className="top">
        <a className="brand" href="/" aria-label="Blamebait">
          <img
            src="/logo.png"
            alt=""
            className="brand__mark"
            width={36}
            height={36}
          />
          <span className="brand__name">
            Blame<span>bait</span>
          </span>
        </a>
        <div className="lang" role="group" aria-label="Language">
          {LANGS.map((l) => (
            <button
              key={l.id}
              type="button"
              className={`lang__btn ${lang === l.id ? "lang__btn--on" : ""}`}
              onClick={() => setLang(l.id)}
            >
              {l.label}
            </button>
          ))}
        </div>
      </header>

      <main>
        <section className="hero">
          <h1 className="hero__brand">
            Blame<span>bait</span>
          </h1>
          <p className="hero__title">
            {i.titleA}
            <span className="hero__accent">{i.titleB}</span>
          </p>
          <p className="hero__sub">{i.subtitle}</p>
        </section>

        <div
          className="workspace"
          style={{ ["--active" as string]: activeStyle?.accent ?? "#e21d12" }}
        >
          <section className="composer">
            <div className="composer__row">
              <div className="username-row">
                <span className="username-row__prefix">@</span>
                <input
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") handleBait();
                  }}
                  placeholder={i.placeholder}
                  autoComplete="off"
                  spellCheck={false}
                  maxLength={39}
                  aria-label={i.username}
                />
              </div>
              <button
                type="button"
                className="cta"
                onClick={handleBait}
                disabled={loading || !ready}
              >
                {loading ? (
                  <>
                    <span className="cta__spin" aria-hidden />
                    {i.baiting}
                  </>
                ) : (
                  i.bait
                )}
              </button>
            </div>

            <div className="control-block">
              <p className="control__label">{i.style}</p>
              <div className="chips" role="group" aria-label={i.styleHint}>
                {styles.map((s) => {
                  const on = s.id === styleId;
                  return (
                    <button
                      key={s.id}
                      type="button"
                      className={`chip ${on ? "chip--on" : ""}`}
                      onClick={() => setStyleId(s.id)}
                      disabled={!ready}
                      title={s.description}
                    >
                      <span
                        className="chip__dot"
                        style={{ background: s.accent }}
                        aria-hidden
                      />
                      {STYLE_LABELS[lang][s.id] ?? s.short}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="control-block">
              <p className="control__label">{i.intensity}</p>
              <div
                className="intensity"
                role="group"
                aria-label={i.intensityHint}
              >
                {intensities.map((x) => {
                  const on = x.id === intensityId;
                  return (
                    <button
                      key={x.id}
                      type="button"
                      data-level={x.id}
                      className={`intensity__btn ${on ? "intensity__btn--on" : ""}`}
                      onClick={() => setIntensityId(x.id)}
                      disabled={!ready}
                      title={x.description}
                    >
                      {INTENSITY_LABELS[lang][x.id] ?? x.name}
                    </button>
                  );
                })}
              </div>
            </div>

            {!ready && !apiError && (
              <p className="status status--muted">{i.loadingOptions}</p>
            )}
            {apiError && (
              <p className="status status--warn" role="status">
                {apiError}
              </p>
            )}
            {error && (
              <p className="status status--error" role="alert">
                {error}
              </p>
            )}
          </section>

          <section className="stage">
            <div className="stage__head">
              <h2>
                <span
                  className={`stage__live ${output || loading ? "" : "stage__live--idle"}`}
                  aria-hidden
                />
                {i.output}
              </h2>
              <button
                type="button"
                className="ghost"
                onClick={handleCopy}
                disabled={!output}
              >
                {copied ? i.copied : i.copy}
              </button>
            </div>
            <div
              className={`out ${loading ? "out--busy" : ""} ${output ? "out--md" : ""}`}
              aria-live="polite"
            >
              {output ? (
                <Markdown>{output}</Markdown>
              ) : (
                <div className="out__empty">
                  <strong>{i.heroAside}</strong>
                  <span className="out__placeholder">{i.subtitle}</span>
                </div>
              )}
            </div>
          </section>

          {dossier && (
            <section className="dossier" aria-label={i.stats}>
              <div className="dossier__head">
                <img
                  className="dossier__avatar"
                  src={dossier.avatar_url}
                  alt=""
                  width={52}
                  height={52}
                />
                <div className="dossier__meta">
                  <h3>{dossier.name || dossier.username}</h3>
                  <a
                    href={dossier.profile_url}
                    target="_blank"
                    rel="noreferrer"
                  >
                    @{dossier.username}
                  </a>
                  {dossier.bio && (
                    <p className="dossier__bio">{dossier.bio}</p>
                  )}
                </div>
              </div>

              <div className="stats">
                <div className="stat">
                  <span className="stat__val">{dossier.public_repos}</span>
                  <span className="stat__label">{i.repos}</span>
                </div>
                <div className="stat">
                  <span className="stat__val">{dossier.followers}</span>
                  <span className="stat__label">{i.followers}</span>
                </div>
                <div className="stat">
                  <span className="stat__val">{dossier.total_stars}</span>
                  <span className="stat__label">{i.stars}</span>
                </div>
                <div className="stat">
                  <span className="stat__val">
                    {dossier.account_age_years}
                    <small style={{ fontSize: "0.55em" }}> {i.years}</small>
                  </span>
                  <span className="stat__label">{i.age}</span>
                </div>
              </div>

              {activity && (
                <p className="dossier__bio" style={{ marginBottom: "0.85rem" }}>
                  <strong>{i.activity}:</strong>{" "}
                  {activity.events_last_30d_approx} evt/30d ·{" "}
                  {activity.commits_in_push_sample} {i.commitsSample}
                  {activity.days_since_last_public_event != null && (
                    <>
                      {" "}
                      · {i.idle}: {activity.days_since_last_public_event}{" "}
                      {i.days}
                    </>
                  )}
                </p>
              )}

              {dossier.roast_hooks?.length > 0 && (
                <>
                  <h2 className="hooks-title">{i.hooks}</h2>
                  <ul className="hooks">
                    {dossier.roast_hooks.map((h) => (
                      <li key={h}>{h}</li>
                    ))}
                  </ul>
                </>
              )}
            </section>
          )}
        </div>
      </main>

      <footer className="foot">
        <span>Blamebait</span>
        <span className="foot__sep" />
        <span>{i.footer}</span>
      </footer>
    </div>
  );
}
