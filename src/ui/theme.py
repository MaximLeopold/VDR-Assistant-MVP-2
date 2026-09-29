"""Shared Streamlit theme helpers for the VDR Assistant."""

from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRAND_LOGO_PATH = PROJECT_ROOT / "assets" / "brand" / "bertelsmann-investments-logo.svg"


APP_STYLES = """
<style>
:root {
  --vdr-brand-red: #e60028;
  --vdr-brand-blue: #002d64;
  --vdr-ink: #172033;
  --vdr-muted: #667085;
  --vdr-line: #dfe4ea;
  --vdr-surface: #ffffff;
  --vdr-soft: #f2f5f8;
  --vdr-life-science: #e8f1ff;
  --vdr-life-science-ink: #174f91;
  --vdr-hr: #f1eafd;
  --vdr-hr-ink: #6541a5;
  --vdr-ad: #fff0e5;
  --vdr-ad-ink: #9a4c12;
  --vdr-logistics: #e6f6f1;
  --vdr-logistics-ink: #186a55;
}

[data-testid="stAppViewContainer"] {
  background: linear-gradient(180deg, #f7f9fc 0%, #f4f6f9 100%);
}

[data-testid="stHeader"] {
  background: rgba(247, 249, 252, 0.88);
}

[data-testid="stSidebar"] {
  border-right: 1px solid var(--vdr-line);
}

[data-testid="stSidebar"] [data-testid="stImage"] img {
  max-width: 176px;
}

.vdr-page-eyebrow {
  color: var(--vdr-brand-red);
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  margin-bottom: 0.35rem;
  text-transform: uppercase;
}

.vdr-page-heading {
  color: var(--vdr-ink);
  font-size: clamp(1.9rem, 3vw, 3rem);
  font-weight: 650;
  letter-spacing: -0.035em;
  line-height: 1.08;
  margin: 0;
}

.vdr-page-lead {
  color: var(--vdr-muted);
  font-size: 1rem;
  line-height: 1.6;
  margin: 0.7rem 0 1.7rem;
  max-width: 720px;
}

[class*="st-key-case-card-"] {
  background: var(--vdr-surface);
  border: 1px solid var(--vdr-line);
  border-radius: 14px;
  box-shadow: 0 8px 26px rgba(20, 45, 74, 0.05);
  min-height: 276px;
  padding: 0.3rem;
}

[class*="st-key-case-card-"]:hover {
  border-color: rgba(230, 0, 40, 0.35);
  box-shadow: 0 12px 30px rgba(20, 45, 74, 0.09);
}

.vdr-card-title {
  color: var(--vdr-ink);
  font-size: 1.12rem;
  font-weight: 650;
  line-height: 1.3;
  margin: 0.2rem 0 0.55rem;
}

.vdr-card-description {
  color: var(--vdr-muted);
  line-height: 1.5;
  min-height: 3rem;
}

.vdr-badge-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin: 0.8rem 0 1rem;
}

.vdr-badge {
  border-radius: 999px;
  display: inline-flex;
  font-size: 0.75rem;
  font-weight: 650;
  padding: 0.3rem 0.62rem;
}

.vdr-badge--life-science { background: var(--vdr-life-science); color: var(--vdr-life-science-ink); }
.vdr-badge--hr-tech { background: var(--vdr-hr); color: var(--vdr-hr-ink); }
.vdr-badge--ad-tech { background: var(--vdr-ad); color: var(--vdr-ad-ink); }
.vdr-badge--logistics-tech { background: var(--vdr-logistics); color: var(--vdr-logistics-ink); }
.vdr-badge--other { background: var(--vdr-soft); color: var(--vdr-muted); }
.vdr-badge--transaction { background: #f6edf1; color: #8f2145; }

.vdr-card-meta {
  color: var(--vdr-muted);
  display: flex;
  font-size: 0.78rem;
  justify-content: space-between;
  margin: 0.25rem 0 0.9rem;
}

.vdr-status { font-weight: 650; }
.vdr-status--published { color: #167252; }
.vdr-status--preparing { color: #8b5b00; }
.vdr-status--attention { color: #ad2635; }

[class*="st-key-case-management-callout"] {
  background: linear-gradient(135deg, #ffffff 0%, #f2f6fb 100%);
  border: 1px solid var(--vdr-line);
  border-radius: 14px;
  margin-top: 1.4rem;
  padding: 0.55rem 0.7rem;
}

[class*="st-key-source-boundary"] {
  background: #eef4fb;
  border: 1px solid #d6e3f2;
  border-radius: 10px;
  color: var(--vdr-brand-blue);
}

[class*="st-key-vdr-cited-sources-"] {
  background: #f7f9fc;
  border: 1px solid var(--vdr-line);
  border-radius: 10px;
  margin-top: 0.75rem;
  padding: 0.25rem 0.55rem 0.45rem;
}

.vdr-source-path {
  color: #31445d;
  font-size: 0.82rem;
  line-height: 1.45;
  overflow-wrap: anywhere;
}

[class*="st-key-support-panel"] {
  background: var(--vdr-surface);
  border: 1px solid var(--vdr-line);
  border-radius: 14px;
  padding: 0.5rem 0.75rem 0.8rem;
}

[class*="st-key-placeholder-mode"] {
  background: var(--vdr-surface);
  border: 1px solid var(--vdr-line);
  border-radius: 14px;
  padding: 1rem;
}

@media (max-width: 900px) {
  [class*="st-key-case-card-"] { min-height: auto; }
  .vdr-page-heading { font-size: 2rem; }

  [data-testid="stHorizontalBlock"]:has([class*="st-key-case-card-"]) {
    flex-wrap: wrap;
  }

  [data-testid="stHorizontalBlock"]:has([class*="st-key-case-card-"])
    > [data-testid="stColumn"] {
    flex: 1 1 280px !important;
    width: auto !important;
  }

  [class*="st-key-case-management-callout"] [data-testid="stHorizontalBlock"],
  [class*="st-key-management-case-"] [data-testid="stHorizontalBlock"] {
    flex-direction: column;
  }

  [class*="st-key-case-management-callout"] [data-testid="stColumn"],
  [class*="st-key-management-case-"] [data-testid="stColumn"] {
    flex: 1 1 100% !important;
    width: 100% !important;
  }
}

@media (max-width: 1050px) {
  [data-testid="stHorizontalBlock"]:has(.st-key-support-panel) {
    flex-direction: column;
    gap: 1rem;
  }

  [data-testid="stHorizontalBlock"]:has(.st-key-support-panel)
    > [data-testid="stColumn"] {
    flex: 1 1 100% !important;
    width: 100% !important;
  }
}
</style>
"""


def apply_app_theme() -> None:
    """Apply shared presentation styles once per Streamlit rerun."""

    st.html(APP_STYLES)


def render_brand(target=st, *, width: int = 176) -> None:
    """Render the approved local Bertelsmann Investments wordmark."""

    if BRAND_LOGO_PATH.is_file():
        target.image(str(BRAND_LOGO_PATH), width=width)
    else:
        target.markdown("**Bertelsmann Investments**")


def render_page_header(
    title: str,
    lead: str,
    *,
    eyebrow: str = "VDR Assistant",
) -> None:
    """Render a consistent application-page heading."""

    safe_eyebrow = escape(eyebrow)
    safe_title = escape(title)
    safe_lead = escape(lead)
    st.markdown(
        f'<div class="vdr-page-eyebrow">{safe_eyebrow}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<h1 class="vdr-page-heading">{safe_title}</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<p class="vdr-page-lead">{safe_lead}</p>',
        unsafe_allow_html=True,
    )
