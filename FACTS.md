# Verified facts (checked 2026-12-12 against the sources linked)

Each item: what the source says, then the link. "Corrects plan" marks where
PLAN.md or HANDOFF.md had it wrong or out of date.

## The Riemann proof (hook)

- 20 Nov 2026: Levent Alpöge (mathematician at Anthropic) posted a note, "I believe
  I have, working with Claude, discovered a proof of the Riemann Hypothesis", with
  a formal proof in Lean (~17.4 million lines). It also covers the Generalized
  Riemann Hypothesis for Dirichlet L-functions.
  https://alpo.ge/remark.pdf ·
  https://en.wikipedia.org/wiki/Alp%C3%B6ge%27s_proof_of_the_Riemann_hypothesis
- Proof finished 16 Nov; announcement held until after Anthropic's IPO on 19 Nov
  (Wikipedia, citing SciAm 24 Nov). Optional colour, not needed.
- "Verified" means machine-checked. 21 Nov: Lean FRO and Mathlib Initiative
  stated "full confidence" in correctness. Andrew Sutherland (MIT) checked it
  independently; 26 Nov he confirmed the shortened versions (Luke Sernau, 25 Nov:
  76,000-line compact and 300,000-line readable). Human peer review and
  understanding of the ideas are still pending. **Corrects plan:** write
  "formally verified by independent checkers", not "verified by two groups".
  https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/ ·
  https://math.mit.edu/~drew/grh/
- Wall Street Journal: Claude did not work autonomously; Alpöge guided it (via
  Wikipedia). Supports the plan's rule: never "Claude proved RH".

## Riemann vs RSA (the "wrong question")

- SciAm, Peter Hall, 24 Nov 2026, "Why solving the Riemann hypothesis won't break
  encryption": the link is primality testing. Miller's deterministic test assumed
  GRH; Rabin's randomized version is what everyone uses. Now GRH is proved,
  Miller's test "officially works" but nobody will switch. Quotes from Carl
  Pomerance ("A random test is quite adequate and faster still") and Eric Bach
  ("We all thought it was true anyway").
  https://www.scientificamerican.com/article/why-solving-the-riemann-hypothesis-wont-break-encryption/
  This is the citable source the plan asked for. It also means the "Riemann
  doesn't break RSA" point is already covered by SciAm: the article should
  answer it fast and move on (which the hook-only decision already does).
- Our own `toycrypto/numth.py` runs Miller-Rabin with fixed bases. A neat aside
  for the author: the primality test inside the experiments is the very
  algorithm the GRH result touches, and its speed doesn't change.

## What the agencies said

- 2 Dec 2026, ONCD/NSA/CISA joint statement (cisa.gov shows "Released December
  02, 2026"). Exact quotes:
  - frontier models "demonstrated the capability to solve some of the most
    complex and previously unsolved problems in the field of mathematics"
  - "American SI companies have disclosed discoveries that impact the security
    of some cryptography currently in use"
  - "recent SI advances do not present an immediate and widespread threat to
    that cryptography"
  - mentions Executive Order 14412 (June 2026), "Securing the Nation Against
    Advanced Cryptographic Attacks".
  https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
- NSA press release dated 2 Dec 2026, "NSA Advises Immediate Transition to
  Post-Quantum Cryptography to Protect National Security Systems". Quote:
  "Frontier SI companies have engaged with the U.S. government to responsibly
  disclose recent discoveries that impact the security of some cryptographic
  systems currently in use."
  https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
- The advisory PDF is titled "Immediate Actions to Push Toward Post-Quantum"
  (file path dated 1 Dec, released with the 2 Dec press release). The curve
  list, verbatim: check for algorithms not approved in CNSA 2.0 or CNSA 1.0
  "(e.g., DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA,
  EdDSA, deprecated Diffie-Hellman groups, pairing-based cryptography)".
  It allows RSA 3K or P-384 as stopgap roots ("2K may be required for legacy
  support"), and hybrid key exchange per RFC 10024.
  **Confirms** the GetBlock reading: everything except P-384/P-521 is flagged.
  https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF

## What the AI labs said (new since the plan)

- 5 Dec 2026, Anthropic and OpenAI joint statement: "researchers at Anthropic
  and OpenAI separately found weaknesses in some of the cryptography that
  protects the internet. The weaknesses are in the underlying mathematics and
  have always existed. These findings do not affect NIST's post-quantum
  standards and they aren't an immediate threat to the public." Unrelated to the
  lattice papers. Methods and timelines not published.
  https://www.anthropic.com/news/joint-statement-cryptography
  **Corrects plan:** the labs have now confirmed a finding exists. Which
  algorithm is still not stated by them.
- FT, 3 Dec (via postquantum.com): two people said the findings did not
  compromise RSA-2048. NYT, 3 Dec: NSA asked both companies to pause
  cryptography research. NYT, 7 Dec (via SciAm 9 Dec): Anthropic used AI to find
  vulnerabilities in elliptic-curve cryptography. All three are anonymous-source
  reporting; attribute to the outlet. FT and NYT are paywalled, not read
  directly. https://postquantum.com/security-pqc/anthropic-openai-cryptography-weaknesses/
- Filippo Valsorda, 2 Dec, "What to Make of the NSA Advisory" (opinion, reading
  between the lines): "256-bit elliptic curves (P-256 and
  Curve25519/X25519/Ed25519) are likely broken or significantly weaker than we
  thought"; RSA and P-384 "might be fine as an interim solution"; ML-KEM and
  ML-DSA "are doing fine". He reasons it's a classical attack.
  https://words.filippo.io/nsa-advisory/
- Don't use: the aviatrix.ai page claiming Anthropic named "ECDSA P-256" with
  "43% of all certificates". Nothing primary supports the specific claim.

## The lattice result (separate story)

- **Corrects plan:** the CIRG statement is dated 30 Nov 2026, not 16 Nov.
  16 Nov is when Anthropic shared the results with CIRG members. Anthropic's
  four lattice papers went public on 30 Nov (postquantum.com).
- CIRG claims: a quantum, quasi-polynomial-time attack on some versions of Ring-
  and Module-LWE; for ML-KEM and ML-DSA it "requires vastly more computation
  than the best previously known attacks", the scale is "galactic" (even 2^1000
  quantum operations would be far below its cost for ML-KEM-512/ML-DSA-44);
  significance is asymptotic in ring degree n, while the standards fix n=256
  and grow rank k. No classical improvement on any mainstream lattice system.
  Recommends continuing the PQC transition.
  https://cirg.org/statements/1/
- Cloudflare, 1 Dec, "Post-quantum cryptography is still safe"; update on 3 Dec:
  moved its full post-quantum target from 2029 to 2027.
  https://blog.cloudflare.com/pq-is-still-safe

## Factoring records (anchor for figure 3)

- RSA-250 (829 bits) factored Feb 2020 by Boudot, Gaudry, Guillevic, Heninger,
  Thomé, Zimmermann: about 2,700 CPU core-years (Intel Xeon Gold 6130, 2.1 GHz).
  https://en.wikipedia.org/wiki/RSA_numbers#RSA-250 · https://arxiv.org/abs/2006.06197
- RSA-260 (862 bits) factored, announced 9 Sep 2026 by Eric Lu (Cognition), with
  a GPU lattice siever built by "a bevy of Devins" (Cognition's coding agent);
  13.5 GPU-years for sieving; claims 10x lower cost than the previous public
  state of the art. His own estimates (GNFS scaling from RSA-250): RSA-1024 about
  546,000 core-years (~$32M on GPUs); RSA-2048 about 6.39 x 10^14 core-years,
  "roughly a billion times harder than RSA-1024 and does not appear to be
  meaningfully affected by this work". Another AI-and-crypto data point that
  fits the article: AI made the attack cheaper by a constant factor, the
  curve's shape didn't move. https://cognition.com/blog/factoring-rsa-260

## Competing coverage to differentiate from

- SciAm 24 Nov (Riemann vs encryption) and SciAm 9 Dec, Peter Hall, "This is the
  math that's freaking out encryption experts": a 2-minute explainer of the
  ECDLP in words, no code, no numbers on attack cost. Our article's difference:
  the reader runs the attacks and sees the cost curve and what "weaker" means
  in bits. https://www.scientificamerican.com/article/how-elliptic-curve-cryptography-works-and-why-ai-could-break-it/

## Not yet checked

- Exact Guardian 21 Nov wording (HANDOFF mentions it). The Wikipedia/Lean FRO
  facts above cover the same ground, so it may not be needed.
- Compute-cost labels for the security-margin chart come from our own measured
  rate (see RESULTS.md), not external figures, so nothing to check there.

## Checked 2026-12-13

- NIST SP 800-57 Part 1 (*Recommendation for Key Management: Part 1 – General*):
  confirms RSA-2048 provides 112 bits of classical security strength (RSA-1024 = 80 bits,
  RSA-3072 = 128 bits). Used in Figure 6 and the security-margin table.
