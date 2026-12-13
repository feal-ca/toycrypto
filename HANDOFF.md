# Crypto article: handoff

Written 2026-12-12. Read this first in a new session, then `PLAN.md` (the angle,
title options, story beats, experiments, figures and facts to check).

## Where things stand (updated 2026-12-12, second session)

- Author decided: Riemann is the hook only; they write the text by 2026-12-15.
- Done: code (`toycrypto/`, `experiments/`, 9 tests passing), full experiment
  run, figures 3-6 in `figures/`, results in `RESULTS.md` and `RESULTS.json`,
  fact check in `FACTS.md`, hero prompts in `HERO.md`.
- Everything is committed (first commit 7d802eb, 2026-12-12).
- Fact check changed the story: Anthropic and OpenAI confirmed on 5 Dec that
  they found weaknesses (not which algorithm); FT says RSA-2048 is unaffected,
  NYT says elliptic curves. SciAm has already covered Riemann-vs-RSA (24 Nov)
  and a short ECDLP explainer (9 Dec). See FACTS.md before writing beat 4.

## Constraint that shapes the work

The TDS writer portal (write.insightmediagroup.io/tds) shows an editors' note: no
AI tools to draft the article or turn ideas into prose. Research, code generation
and light proofreading are fine. So Claude builds experiments, figures, fact
checks and notes. The author writes the prose. `PLAN.md` holds story beats on
purpose, not draft text. Don't paste anything into the portal.

## Next steps, in order

1. Review `article/draft.md` and `article/moments.md`, pick final title, and
   adapt/rewrite on the TDS web portal from `article/tds-paste.html` (images
   embedded, ready to paste).
2. Optional: add an inset to `fig3_factoring.png` if desired.

## Update 2026-12-13

- Verified NIST SP 800-57 Part 1 citation for RSA-2048 = 112-bit security
  (added to `FACTS.md`).
- Generated hero image (`figures/hero.jpg`, Option A, no text) and fixed top
  label overlap in `figures/fig6_security_margin.png`.
- Wrote `article/moments.md`, `README.md`, full publishable base draft
  `article/draft.md`, and paste-ready `article/tds-paste.html`.
- Ran two independent pro-model reviews (Crypto & Math Skeptic + TDS Editor /
  Cold Reader), applied all factual/math/editorial fixes, and published the
  public repo at `https://github.com/feal-ca/toycrypto`.

## Timing

The encryption hook dates from 2 Dec. Aim to submit within about a week of
2026-12-12, before the holiday lull. The Riemann/RSA search question should keep
pulling Google traffic after the news fades.

## Research numbers (Google Trends via Firecrawl, 2026-12-12)

- "riemann hypothesis": spike on Nov 20 to 21, about 8x the "navier stokes" peak
  of Sep 12 on the same scale; still about 5x its old baseline in December.
- Rising next to "riemann hypothesis": "rsa" +600%, "riemann hypothesis eli5",
  "anthropic riemann hypothesis", "riemann hypothesis lean".
- Rising this week: "ai threats to digital security" +2,000%; next to "AI
  encryption": "bitcoin ai encryption fears" +600%, "can ai break encryption".
- "P vs NP": low volume; "did ai solve p vs np" is a breakout from near zero.
- TDS coverage: a Riemann explainer for data scientists exists; nothing found on
  the encryption warning or on Riemann vs RSA.

## Sources

- Joint statement, ONCD/NSA/CISA, 2 Dec 2026:
  https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
- NSA press release (immediate PQC transition):
  https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
- Advisory PDF: https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF
- Filippo Valsorda's reading (opinion; 256-bit curves): https://words.filippo.io/nsa-advisory/
- CIRG statement on Anthropic's lattice findings (presented 16 Nov): https://cirg.org/statements/1/
- Cloudflare, "Post-quantum cryptography is still safe": https://blog.cloudflare.com/pq-is-still-safe
- Ars Technica explainer: https://arstechnica.com/security/2026/12/nsa-advises-immediate-transition-to-quantum-safe-crypto-what-you-should-know/
- Riemann: Wikipedia "Alpöge's proof of the Riemann hypothesis"; NYT 20 Nov; Guardian
  21 Nov (two groups verify); SciAm follow-up on independent verification.
- Existing TDS Riemann explainer to link or differentiate from: search TDS for "a
  data scientist's route into the Riemann hypothesis".

## Not related, but running

SPH learned-simulator evaluations finished on 2026-12-12; results table in
`../SPH/HANDOFF.md`. Nothing runs in the background.
