# Moments for the Crypto article

Traced to `PLAN.md`, `FACTS.md`, `RESULTS.md`, `RESULTS.json`, and `toycrypto/`.

## 1. Why I built these toy attacks
- **What happened:** Between 20 Nov and 5 Dec 2026, a formal proof of the Riemann Hypothesis (Alpöge with Claude), four lattice papers, a joint ONCD/NSA/CISA warning, and an Anthropic/OpenAI confirmation landed back to back. Google searches spiked on whether proving Riemann breaks RSA.
- **Move:** 1 (a reason that belongs to a person).
- **Source:** `PLAN.md` ("Why this, why now"), `FACTS.md`.
- **In text:** I wanted to separate the question everyone was Googling from the one the NSA advisory was actually pointing at, so I wrote small factoring and elliptic-curve attacks in pure Python and measured the cost curves myself.

## 2. Miller-Rabin sitting in my own helper file
- **What happened:** `toycrypto/numth.py` uses Miller-Rabin with 12 fixed prime bases to generate test primes. According to SciAm (24 Nov, quoting Pomerance and Bach), Miller's deterministic test is the exact algorithm that assumed GRH, yet nobody switches away from randomized Miller-Rabin.
- **Move:** 6 (a small aside / good surprise).
- **Source:** `toycrypto/numth.py:9-30`, `FACTS.md` ("Riemann vs RSA").
- **In text:** My own prime generator uses Miller-Rabin, the randomized cousin of the exact test GRH makes deterministic, and proving the hypothesis didn't shave a microsecond off it.

## 3. Stopping baby-step giant-step at 40 bits
- **What happened:** Baby-step giant-step took fewer point additions than Pollard rho (1.27 million at 40 bits) because it never wastes steps on a random walk, yet it stores $\sqrt{n}$ points in a Python dict, so I stopped it at 40 bits and pushed Pollard rho to 48 bits (44.7 million additions, constant memory).
- **Move:** 2 (a constraint and the improvisation around it).
- **Source:** `toycrypto/attacks.py:70-124`, `RESULTS.md`, `RESULTS.json`.
- **In text:** Baby-step giant-step is cleaner to read and takes fewer steps, yet storing $\sqrt{n}$ points in memory made me stop it at 40 bits; Pollard rho runs in constant memory, which let me reach 48 bits on a laptop and is why real attacks use it.

## 4. Noisy wall-clock times on a hybrid laptop CPU
- **What happened:** The laptop (Intel i7-13620H, 6 performance + 4 efficiency cores, 16 threads) ran experiments alongside other jobs. Under full load, per-process throughput ranged from 112k to 314k point additions per second (316k alone on one core, 2.6 million across all 16 threads). Counting operations instead of seconds recovered clean slopes (0.52 for rho, 0.51 for BSGS vs 0.50 theory).
- **Move:** 7 (detail you can see) + 4 (the thing that is still messy, said plainly).
- **Source:** `RESULTS.md`, `RESULTS.json` (`ecdlp.throughput`).
- **In text:** Wall-clock seconds jittered by 2x to 3x across mixed performance and efficiency cores, so I tracked point additions directly; those landed on a slope of 0.52 bits per doubling, right next to the theoretical 0.5.

## 5. Constant-factor AI speedups vs exponent cuts
- **What happened:** In September 2026, Cognition factored RSA-260 (862 bits) using a GPU lattice siever written by coding agents at a claimed 10x lower cost, yet their own GNFS scaling still puts RSA-2048 at $6.39 \times 10^{14}$ core-years (matching my $6.3 \times 10^{14}$ curve).
- **Move:** 3 (contrast with what headlines imply) / 8 (author's verdict).
- **Source:** `FACTS.md` ("Factoring records"), `RESULTS.md`, `RESULTS.json`.
- **In text:** Better engineering, even AI-written GPU code that cuts cost by 10x, shifts the curve down by a constant without bending it. Moving RSA-2048 or P-256 into reach takes a mathematical shortcut that shrinks the exponent.

## 6. What nobody outside the disclosure knows yet
- **What happened:** Anthropic and OpenAI confirmed on 5 Dec that both found weaknesses in underlying math, without naming the algorithm, attack complexity, or timeline. Valsorda's reading (256-bit curves) and FT/NYT leaks are inferences and anonymous reporting.
- **Move:** 4 (what is still unknown, said plainly) + 8 (author's verdict) + 9 (plain next step).
- **Source:** `FACTS.md` ("What the AI labs said"), `PLAN.md`.
- **In text:** Nobody outside the disclosure has published the attack's exponent, so we cannot tell yet whether 256-bit curves sit at $2^{100}$ or $2^{70}$. We do know where P-384 and ML-KEM sit, which is enough to act on Monday.

## Opinions backed by evidence
1. The Riemann/RSA panic asks the wrong question; the useful question for any cryptographic headline is how many bits it removes from the attacker's exponent.
2. You do not need to wait for a published break to inventory ECDSA/ECDH keys and enable hybrid post-quantum TLS, because P-384 and ML-KEM are already standardized and shipping.
3. Pure-Python toy implementations are enough to verify the scaling laws yourself, as long as you count operations and anchor extrapolations to real records (RSA-250, NIST SP 800-57).
