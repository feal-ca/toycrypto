# Results (2026-12-12)

Numbers for the author to write from. Raw data in `data/`, all fitted values in
`RESULTS.json`. Laptop: Intel i7-13620H (6 performance + 4 efficiency cores,
16 threads), pure Python 3.14, no GPU.

Reproduce: `python3 -m unittest` (9 tests), `python3 -m experiments.run`
(~10 min), `python3 -m experiments.throughput` (~40 s),
`python3 -m figures.make_figures`.

## E1 factoring (figure 3)

| method | sizes run | slope, log2 seconds per bit | theory | median at largest size |
|---|---|---|---|---|
| trial division | 20 to 52 bits | 0.49 | 0.5 (sqrt N) | 5.1 s at 52 bits |
| Pollard rho | 20 to 96 bits | 0.27 | 0.25 (N^1/4) | 35 s at 96 bits |

- Extrapolated to RSA-2048 on one core: Pollard rho about 10^152 years.
- Number field sieve curve, scaled so RSA-250 (829 bits) costs 2,700
  core-years: RSA-2048 comes out at 6.3 x 10^14 core-years. Cognition's
  independent estimate is 6.39 x 10^14 (FACTS.md), so the curve checks out.
- On the figure, the sieve line crosses "age of the universe" (on one core)
  around 1,500 bits.
- Caveat: these timings ran alongside other jobs on mixed cores, so single
  points can be ~2-3x slow. Irrelevant on a 300-decade axis; don't quote the
  seconds to more than one digit.

## E2 elliptic-curve discrete log (figures 4, 5)

- Random curves with prime group order, 16 to 48 bits; 8 keys per size; every
  key recovered (128/128).
- Work, in point additions: slope 0.52 (Pollard rho) and 0.51 (BSGS) in log2
  per bit; theory 0.5. Doubling every ~1.9 bits. This is the clean number:
  operation counts don't depend on the machine.
- Biggest: 48-bit curve, rho needs a median 44.7 million point additions,
  about 2.4 minutes on one core alone.
- BSGS needs fewer steps (no wasted walk) but stores sqrt(n) points, so it was
  stopped at 40 bits. Rho uses constant memory, which is why it's what people
  run at scale.
- Throughput (`data/throughput.json`): one core alone 316k additions/s; all 16
  threads together 2.6 million/s. Per-process rates under full load range
  112k to 314k/s, the efficiency cores and shared performance cores being
  slower.

Figure 4: curve y² = x³ + 11x + 236 mod 433, 409 points counting the point at
infinity, prime order, so every point is a multiple of G. Arrows show G to 6G:
each step is easy, and the path jumps around with no visible pattern. That's
the discrete log problem in one picture.

## Figure 6: what "weaker" means

Years for 2^b operations at this laptop's 2.6 million/s:

| level | years | note |
|---|---|---|
| 2^64 | ~220,000 | |
| 2^80 | ~1.5 x 10^10 | about the age of the universe |
| 2^100 | ~10^16 | |
| 2^112 | ~10^20 | NIST's rating for RSA-2048 |
| 2^128 | ~10^25 | P-256 before December |
| 2^192 | ~10^44 | P-384 |

Read it as relative: each 10 bits of security removed is ~1,000x cheaper. A
real attacker's code is far faster than this Python and runs on far more
hardware, which moves every bar left by the same amount without changing the
gaps. Before quoting "112 bits for RSA-2048", cite NIST SP 800-57 Part 1
(not yet checked in FACTS.md).

## E3 toy LWE (optional section)

n=64, m=256, q=3329 (ML-KEM's modulus), 2,000 encrypted bits per noise level:
zero decryption errors up to noise sigma 16; 0.25% at sigma 24; 1.7% at 32.
Too little noise makes the secret easy to recover; too much and you can't
decrypt your own messages. Real schemes pick parameters between the two.
