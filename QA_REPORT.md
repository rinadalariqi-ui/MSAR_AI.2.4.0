# MASAR AI — Quality Assurance Report

**Release:** MASAR AI Exclusive Upgrade  
**QA date:** 2026-12-01  
**Automated test command:** `python -m pytest -q`

## Executed checks

| Check | Result | Evidence |
|---|---|---|
| Python syntax compilation | PASS | `py_compile` completed for all application modules and catalog audit script |
| Automated test suite | PASS | **38 passed** |
| Eligibility engine | PASS | Eligible, failed, missing, scale mismatch, missing language rule, and major false-positive cases covered |
| GPA validation | PASS | NaN rejected; supported 4.0, 5.0 and 100 scales checked; no scale conversion is performed |
| Language score validation | PASS | IELTS and Duolingo limits checked independently; no cross-test conversion is performed |
| Major normalization | PASS | Arabic/English aliases and phrase-boundary matching tested |
| Trust policy | PASS | Unverified records, HTTP, and example.org destinations are blocked |
| Catalog validation | PASS | 20 demo records load; missing columns and duplicate IDs (including whitespace variants) are rejected |
| Catalog audit utility | PASS | Reports all 20 records as Demo and zero verified application links |
| Workspace restore | PASS | Dedicated tests cover versioning, size limits, GPA/test-score validation, ID filtering, and allow-listed status/task values |
| Responsive styling | Code-reviewed only | CSS includes narrow-screen rules; no device/browser test was run |

## Not tested in this environment

- Streamlit runtime/browser launch. Streamlit is not installed; package installation was attempted, but package-index DNS/network access failed.
- End-to-end interactive browser workflows, visual regression and actual UI screenshots.
- Real Android/iOS devices and responsive viewport testing.
- Screen-reader and keyboard-only accessibility audit.
- Streamlit Community Cloud deployment and cold-start behavior.
- Multi-user isolation: there is no authentication or multi-user database implementation.
- External scholarship-source verification: all 20 included records are synthetic demo records.

## Improvements in this release

1. Tightened eligibility semantics: an absent English-test requirement is now treated as unknown, not as an automatic pass.
2. Fixed major matching to use phrase boundaries, preventing substring false positives such as `Art` matching `Earth Science`.
3. Added test-specific input bounds for IELTS, TOEFL and Duolingo scores without converting between score systems.
4. Added validation of the profile at the final review step.
5. Made scholarship search literal rather than regex-based, so punctuation in a query cannot break filtering.
6. Added a read-only catalog audit script and a blank catalog template.
7. Added data-governance and security/deployment-boundary documentation.
8. Preserved the eligibility-first rule engine and TF-IDF/cosine similarity as a secondary ranking signal only.
9. Kept official-link display gated by verified status and HTTPS.
10. Kept profile, saved items, chat and journey progress session-scoped; added user-controlled JSON workspace backup/restore.

## Known limitations and production blockers

- All 20 catalog records are synthetic demo data. Their scholarship names, requirements, universities, deadlines, funding and URLs must not be treated as real opportunities.
- Catalog audit reports 20 Demo records, zero verified application links, and 20 records without verified application destinations.
- When Gemini or Ollama is unavailable, the assistant falls back to deterministic local retrieval/rule logic. Ollama integration is implemented but was not live-tested against an installed Ollama service/model in this environment.
- Profile, saved items, comparisons, chat and journey progress are held in Streamlit session state. They can be lost when the session resets; the JSON backup is user-controlled and is not encrypted cloud storage.
- There is no authentication, persistent per-user database, consent flow, or account deletion workflow.
- Application statuses are user-entered and not verified by MASAR.
- Journey map station selection and task checkboxes are functional Streamlit controls; the SVG itself is a visual progress representation, not directly clickable.
- The current build cannot honestly be called production-ready for real student data until the production blockers above are implemented and audited.

## Release recommendation

Suitable for a clearly labeled hackathon/demo presentation after dependencies are installed and a local visual smoke test is completed. **Not approved for collecting sensitive student records or for a live multi-user production launch.**


## Exclusive visual and AI update checks (2026-12-01)

| Check | Result | Evidence |
|---|---|---|
| Python syntax compilation | PASS | Application and provider modules compile successfully |
| Automated suite | PASS | 38 tests passed, including Ollama provider behavior using mocked HTTP responses |
| Catalog audit | PASS WITH DEMO LIMITATION | 20 records; all 20 remain Demo; zero verified HTTPS application links |
| Gemini integration code | IMPLEMENTED, NOT LIVE-TESTED | Official `google-genai` SDK integration is included; no user API key was available |
| Streamlit browser launch | NOT RUN | Streamlit is not installed in this build environment |
| Visual/mobile interaction testing | NOT RUN | Requires local Streamlit runtime and browser/device |

The refreshed UI uses aubergine/violet and emerald/mint. Dashboard shortcuts route to profile, discovery, journey and assistant pages. The six journey stations remain controlled through actual Streamlit buttons and task checkboxes; the SVG path is still a visual progress graphic, not itself a clickable control.


## 2.3.0 local LLM update (2026-12-01)

| Check | Result | Evidence |
|---|---|---|
| Python syntax compilation | PASS | `MASAR.py` and `ai_provider.py` compile |
| Automated test suite | PASS | 38 tests passed |
| Ollama integration behavior | PASS — MOCKED | Provider selection and generated response parsing tested with mocked local HTTP responses |
| Live Ollama installation/model inference | NOT RUN | Ollama and Qwen model are not installed in this build environment |
| Gemini live inference | NOT RUN | No API key was supplied |

The new Ollama provider uses `http://localhost:11434` by default and `qwen2.5:3b` as its default model. Users must install Ollama and download the model separately; see `docs/OLLAMA_SETUP.md`. No model weights are bundled.
