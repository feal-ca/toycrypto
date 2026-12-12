# AI, primes and encryption: article plan

Started 2026-12-12. Status: plan and story beats only. Nothing built yet.

TDS rule (writer portal, seen 2026-12-12): the prose has to be the author's own.
AI help is fine for research, code and light proofreading. So the beats below are
notes to write from. They are not draft text to paste.

## Why this, why now

- Nov 20: Levent Alpöge (Anthropic) announced a proof of the Riemann hypothesis
  found with Claude. The Guardian reported on Nov 21 that two groups had verified
  it. On Google Trends, "riemann hypothesis" spiked about 8x higher than "navier
  stokes" did after OpenAI's September claim, and it is still about 5x its old
  baseline.
- Rising queries next to "riemann hypothesis" include "rsa" (+600%) and "riemann
  hypothesis eli5". People are asking whether the proof breaks encryption.
- Nov 16: Anthropic presented an AI-found quantum attack on structured lattices
  (Ring-/Module-LWE). Per the CIRG statement it is asymptotic, unstructured
  lattices are untouched, and current NIST standards are still considered safe.
- Dec 2: ONCD, NSA and CISA joint statement: "American SI companies have
  disclosed discoveries that impact the security of some cryptography currently
  in use", with no "immediate and widespread threat". It ties this directly to
  models solving "previously unsolved problems in the field of mathematics".
  The NSA advisory calls for an immediate move to post-quantum crypto.
- Filippo Valsorda's reading (Dec 2): the advisory points to 256-bit elliptic
  curves (P-256, X25519, Ed25519) being broken or much weaker, probably by a
  classical attack. This is an inference. Nobody has published a break.
- Google rising queries this week: "ai threats to digital security" +2,000%,
  "can ai break encryption", "bitcoin ai encryption fears" +600%.
- TDS coverage found: a Riemann explainer for data scientists (prime-count time
  series). Nothing on the encryption warning, and nothing linking the two.

Window: the encryption story is about 10 days old. Aim to submit within a week,
before the holiday lull. If TDS review takes long, the Riemann/RSA question still
carries search traffic after the news fades.

## The angle

People are asking the wrong question ("does the Riemann proof break RSA?") about a
real event (an encryption warning that followed AI math results). The article
answers the wrong question with code, then uses the same code to show where the
real pressure is: how hard a discrete log on an elliptic curve is, and what
"significantly weaker" would mean in numbers.

Reader promise: after 15 minutes you can explain to a colleague what was and
wasn't broken, and you've run the attacks that set the security margins.

## Title options

Recommended (result with a twist, matches the searches):
- "An AI-Assisted Proof of the Riemann Hypothesis Doesn't Break RSA. Something Else Might."

Alternatives:
- "Can AI Break Encryption? I Attacked Toy Versions of RSA and Elliptic Curves to Find Out"
- "How to Break a Toy Elliptic Curve in Python, and What the NSA's Warning Means for Real Ones" (how-to family)
- "I Broke a [N]-bit Elliptic Curve on My Laptop. Here's What It Would Take at 256 Bits" (fill N from the experiment)

Don't write "Claude proved the Riemann hypothesis". The claim is Alpöge's, made
with Claude, and verified by others.

## Story beats

1. **Hook (news, ~150 words).** Three weeks, three headlines: a 167-year-old prime
   number problem falls with an AI's help; then a US agencies' statement linking AI
   math results to "cryptography currently in use"; then the NSA saying move off
   current public-key crypto immediately. Then the question everyone typed into
   Google: does proving Riemann break RSA? Answer up front: no. Then the turn:
   but the warning is real, and it points somewhere else.

2. **What RSA bets on (short, with code).** RSA is safe only while factoring a
   product of two big primes is slow. Experiment E1: time factoring semiprimes
   of growing size (trial division, then Pollard rho), plot time against bits,
   extrapolate to 2048 bits. Reader sees the wall.

3. **What the Riemann hypothesis is about (short, one figure).** It's about how
   primes are distributed on average: the error between the prime count pi(x)
   and Li(x). Figure: pi(x) - Li(x) with the sqrt(x) log(x) envelope that RH
   implies. Key point: RH tells you how many primes there are near x, not which
   two primes multiply to your N. Many algorithms (Miller's deterministic
   primality test, for example) already assumed RH, so a proof changes their
   status from "conditional" to "proven". It doesn't make factoring faster. Rerun
   E1 "with RH true": nothing changes, which is the point. (Check this claim with
   a number theorist's source before publishing.)

4. **The real story: what the agencies flagged (facts only, hedged).** Joint
   statement wording, the NSA advisory, the curves that cryptographers believe
   are implicated, and the Anthropic lattice result and its limits. Make clear
   what's on record and what's inference (Valsorda's reading).

5. **Elliptic curves in one picture (the shareable visual).** Experiment E2: a
   small curve over F_p. Scatter plot of its points (the "cloud" that makes a
   good hero or LinkedIn image). Explain the discrete log problem with that
   picture: walking k steps is easy, finding k is hard.

6. **Breaking it on a laptop.** E2 continued: baby-step giant-step and Pollard rho
   on curves from 16 to ~48 bits. Plot time against bits, fit the sqrt(n) slope.
   Extrapolate: 256-bit curve = about 2^128 operations. Then the key chart: what
   "significantly weaker" would mean. Lines for 2^128, 2^100, 2^80, 2^64, with
   rough real-world compute costs, and where P-384 sits. This chart is the
   argument of the article.

7. **Post-quantum in one paragraph plus a toy.** What ML-KEM/ML-DSA are (lattice
   based), why Anthropic's result targeted *structured* lattices, and why that's
   still considered safe in practice. Optional E3: a toy LWE encryption in 30
   lines, to show the noise idea. Cut if the article runs long.

8. **What to do Monday (checklist).** For readers who ship software: inventory
   where you use ECDSA/ECDH (TLS, SSH keys, JWT signing, wallets), check whether
   your stack already does hybrid post-quantum key exchange, don't roll your own.
   Link the NSA advisory and NIST standards. Keep it practical and short.

9. **Close.** Back to the opener: the useful question isn't "is X solved" but
   "what does the attacker's cost curve look like now". Link the repo.

## Experiments (all CPU, laptop, pure Python + numpy)

- E1 factoring: semiprimes of 20 to ~70 bits; trial division and Pollard rho;
  5 repeats per size; log-time plot and fitted slope; extrapolation to 2048 bits
  (label it clearly as extrapolation; real attacks use the number field sieve,
  so add GNFS's published complexity as a second line rather than pretending
  rho is the state of the art).
- ~~E1b prime counting~~: dropped (Riemann is hook only).
- E2 ECDLP: implement curve arithmetic over F_p (affine, or Jacobian if slow);
  pick random curves with prime order of 16 to ~48 bits; BSGS and Pollard rho;
  5 repeats per size; fit the slope (expect ~0.5 in log2 time vs bits).
- E3 toy LWE (optional).
- Tests: point addition against a known small-curve table; BSGS/rho recover a
  planted k; factoring checks p*q == N.
- Everything here is textbook (any crypto course covers BSGS, rho, LWE toys).
  No real keys, no real-world targets.

## Figures

1. Hero: illustration (not a chart), e.g. a prime spiral dissolving into a padlock.
   Gemini prompt to be written later.
2. ~~pi(x) - Li(x) with the RH envelope~~: dropped (Riemann is hook only).
3. Factoring time vs bits with extrapolation (rho and GNFS lines).
4. Points of a small elliptic curve over F_p (LinkedIn image candidate).
5. ECDLP time vs bits, fitted slope.
6. "Security margin" chart: 2^128 down to 2^64 with compute-cost labels.

## Facts to verify before publishing

- Exact date and status of the Alpöge proof and the verifications (Guardian
  Nov 21, SciAm follow-up). Don't overstate "verified".
- CIRG statement date on Anthropic's lattice findings (Nov 16) and its exact claims.
- Joint statement quotes (cisa.gov, Dec 2) and NSA advisory title and date (Dec 1/2).
- Which curves the NSA inventory flags (the GetBlock explainer says all except
  P-384 and P-521; check the advisory PDF itself).
- The claim that RH doesn't speed up factoring: find a citable source.
- Valsorda's reading is opinion; attribute it as such.

## Decisions (author, 2026-12-12)

- Riemann is the hook only. Beat 3 shrinks to two or three sentences inside the
  hook (RH is about how primes are spread on average, not about finding the two
  primes behind N). E1b and figure 2 are dropped.
- The author writes the text within 3 days of 2026-12-12, so by 2026-12-15.
