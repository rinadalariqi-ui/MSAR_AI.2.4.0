# MASAR AI — Visual & AI Integration Update

- Preserved the existing bilingual scholarship discovery, eligibility, profile, compare, saved-items, journey and workspace features.
- Refreshed the visual identity with aubergine/violet and emerald/mint, glass-like surfaces, responsive cards, calmer spacing and updated typography.
- Added MASAR-branded Gemini provider integration using Google's official `google-genai` SDK.
- Gemini is optional and requires the user's own private API key. Local deterministic fallback remains available without a key or when provider access fails.
- Added direct dashboard shortcuts to the profile, discovery, journey and assistant pages.
- Added setup instructions and secret-file examples; actual secret files are ignored by Git.

## Verification

- Python syntax compilation: passed.
- Existing automated test suite: 35 passed.
- Streamlit browser/device visual testing: not performed in this build environment.
- Live Gemini request: not tested because no API key was supplied.
- Bundled scholarship catalog remains synthetic demo data, not verified live opportunities.


## Visual release — MASAR FUTURE

- Reworked the application into a futuristic dark interface with deep violet and emerald lighting.
- Added glass-like panels, depth shadows, hover lift, illuminated controls and animated hero sweep.
- Replaced the book illustration with a custom SVG AI core, orbital rings and floating particles.
- Added responsive hero behavior and reduced-motion accessibility handling.
- Preserved the existing navigation, profile, scholarship, matching, journey, comparison, saved-items and assistant logic.


## 2.3.0 — Local generative assistant

- Added optional Ollama provider for genuine local language-model responses without an API key.
- Provider priority: configured Gemini, available local Ollama, then the existing deterministic fallback.
- Added bounded conversation history and academic/catalog context to Ollama requests.
- Added setup guide for Windows and transparent in-app provider status.
- The local language model must be installed and running separately; it is not bundled in the ZIP.


## 2.4.0 — Cloud assistant
- Added Groq OpenAI-compatible cloud inference as the primary assistant provider.
- Reads `GROQ_API_KEY` from environment or Streamlit secrets; key stays server-side.
- Keeps Gemini and local Ollama as optional fallbacks.
- Updated UI provider status and added cloud deployment guide for Streamlit Community Cloud.
- Free-tier and hosting quotas apply; live cloud inference requires the owner to configure a valid secret.
