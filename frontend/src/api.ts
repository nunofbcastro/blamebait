export type Style = {
  id: string;
  name: string;
  short: string;
  description: string;
  accent: string;
};

export type Intensity = {
  id: string;
  name: string;
  description: string;
};

export type ProfilePreview = {
  username: string;
  name: string | null;
  bio: string | null;
  avatar_url: string;
  profile_url: string;
  public_repos: number;
  followers: number;
  following: number;
  total_stars: number;
  account_age_years: number;
  top_languages: [string, number][];
  top_repos: {
    name: string;
    description: string | null;
    language: string | null;
    stars: number;
    forks: number;
  }[];
  roast_hooks: string[];
  recent_activity: {
    events_last_30d_approx: number;
    commits_in_push_sample: number;
    days_since_last_public_event: number | null;
    recent_commit_messages: string[];
  };
};

export type RoastResult = {
  username: string;
  style: string;
  style_name: string;
  intensity: string;
  intensity_name: string;
  lang: string;
  result: string;
  dossier: ProfilePreview;
};

const BASE = import.meta.env.VITE_API_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? JSON.stringify(body);
    } catch {
      /* ignore */
    }
    throw new Error(typeof detail === "string" ? detail : "Request failed");
  }

  return res.json() as Promise<T>;
}

export function fetchStyles() {
  return request<{ styles: Style[] }>("/api/styles");
}

export function fetchIntensities() {
  return request<{ intensities: Intensity[] }>("/api/intensities");
}

export function fetchProfile(username: string) {
  return request<ProfilePreview>(`/api/profile/${encodeURIComponent(username)}`);
}

export function roastUsername(
  username: string,
  style: string,
  intensity: string,
  lang: string
) {
  return request<RoastResult>("/api/roast", {
    method: "POST",
    body: JSON.stringify({ username, style, intensity, lang }),
  });
}
