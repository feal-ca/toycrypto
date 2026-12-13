<!--
Target: ~9 minutes (~1,900-2,100 prose words, code excluded).
Primary keyword: AI Riemann hypothesis proof RSA / elliptic curve cryptography python attack.
Secondary: Pollard rho ECDLP python, NSA post-quantum advisory 2026, 256-bit elliptic curve security margin, toy LWE python.

Publishing metadata
  Title: An AI-Assisted Riemann Hypothesis Proof Doesn't Break RSA, Even as the NSA Flags Elliptic Curves
  Subtitle: Running textbook factoring and 48-bit elliptic-curve attacks in pure Python to measure the security margin on 256-bit keys
  SEO title (<=60): AI Riemann Proof, RSA, and NSA Elliptic-Curve Warning
  Meta description (<=155): Run factoring and 48-bit Pollard rho curve attacks in Python to see why the AI Riemann proof leaves RSA-2048 intact and what the NSA warning means.
  Tags: Cryptography, Python, Mathematics, Cybersecurity, Data Science
  Categories: Cybersecurity, Data Science, Math, Python
  Hero image: ../figures/hero.jpg (no text, 1344x756)

Trace note: All experimental numbers trace to RESULTS.json, RESULTS.md, and data/*.csv,
produced by experiments/run.py and experiments/throughput.py on toycrypto/ (9 unit tests passing).
Historical and news facts trace to FACTS.md and NIST SP 800-57 Part 1.
Moments used: #1 (colleagues asking / 3 colliding headlines), #2 (Miller-Rabin in numth.py),
#3 (BSGS RAM limit at 40 bits), #4 (hybrid laptop CPU jitter & operation counts),
#5 (RSA-260 10x speedup vs GNFS wall), #6 (unpublished exponent / open margin).
-->

# An AI-Assisted Riemann Hypothesis Proof Doesn't Break RSA, Even as the NSA Flags Elliptic Curves

### Running textbook factoring and 48-bit elliptic-curve attacks in pure Python to measure the security margin on 256-bit keys

![Flat editorial illustration of a dense symmetric cloud of brass and ivory elliptic-curve points on a midnight-navy blueprint grid, with an orange arrowed path hopping across seven points into a flat brass pin-tumbler circle](../figures/hero.jpg)
*Points on an elliptic curve over a finite field look like a symmetric cloud of dots. Walking forward along them is cheap; reversing the walk is the hard problem behind modern TLS and SSH keys.*

Over two weeks between late November and early December 2026, three cryptography headlines piled on top of each other. On November 20, Levent Alpöge at Anthropic, working with Claude, posted a formal Lean proof of the Riemann Hypothesis (and the Generalized Riemann Hypothesis for Dirichlet L-functions), soon machine-checked by independent checkers including the Lean FRO and Andrew Sutherland at MIT while human peer review remains pending. On December 2, US cyber agencies (ONCD, NSA, and CISA) warned that AI companies had disclosed math discoveries affecting cryptography currently in use, paired with an NSA push toward post-quantum standards. Three days later, Anthropic and OpenAI confirmed that both labs had independently found mathematical weaknesses in widely used cryptography, without naming the algorithm.

People quickly blended those stories into one. Searches linking the Riemann Hypothesis to RSA spiked, and I even had colleagues asking me directly whether proving a 167-year-old theorem about prime numbers had just broken internet encryption.

No. Proving the Riemann Hypothesis does not speed up factoring, so RSA-2048 is fine. The agencies' warning points somewhere else: at 256-bit elliptic curves, the math protecting most modern TLS connections, SSH keys, and cryptocurrency wallets.

Because neither lab has published the attack, nobody outside the disclosure knows how much weaker those curves might be. I wanted a concrete way to explain what is going on, both to my colleagues and to myself, so I wrote textbook factoring and elliptic-curve attacks in pure Python and ran them on my laptop. The goal is simple: see how these security margins scale in code, and what shaving bits off a 256-bit key means in practice.

![Two-panel animation on y^2 = x^3 + 11x + 236 mod 433: left panel steps forward from G to 12G; right panel runs Pollard's rho tortoise and hare until they collide and recover k = 12](../figures/ecdlp_walk.gif)
*The whole problem behind the NSA warning in ten seconds. Left: walking forward from `G` to `12G` on a 409-point curve is instant, bouncing chaotically across the grid. Right: Pollard's rho hunts for the hidden step count `k = 12` by running two walkers until they collide.*

## Why the Riemann proof leaves RSA alone

RSA rests on a one-way street. Multiplying two large primes `p` and `q` to get `N = p * q` takes microseconds. Starting from `N` and recovering `p` and `q` is slow.

Because the Riemann Hypothesis is about primes, it is easy to assume a proof breaks factoring. It does not. The hypothesis bounds how closely the count of primes up to `x` tracks a smooth curve for all large `x` (keeping the error within `O(sqrt(x) log x)`). Knowing roughly how densely primes sit near `10^308`, the scale of a 1024-bit factor of RSA-2048, gives you no shortcut to the two specific primes hiding inside your `N`.

There is one place where the Generalized Riemann Hypothesis touches cryptography, and that is primality testing. Miller's deterministic test assumed it, so a proof promotes that test from conditional to proven. Nobody will switch in practice. As mathematicians Carl Pomerance and Eric Bach told *Scientific American*, everyone already runs the randomized Miller-Rabin test, which is faster and accurate enough. My own prime generator in `toycrypto/numth.py` uses Miller-Rabin with 12 fixed bases (exact for every integer below `3.3e24`). Proving the theorem did not change a line of it.

To see the factoring wall firsthand, I timed two textbook methods on random products of two equal-sized primes in 4-bit steps: trial division from 20 to 52 bits, and Pollard's rho (with Brent's cycle-finding) from 20 to 96 bits, taking the median of 8 single-process runs per size on an Intel i7-13620H laptop. Trial division checks odd divisors up to `sqrt(N)`. Pollard's rho iterates `y = (y^2 + c) mod N`, batches differences every 128 steps, and takes a `gcd` to catch when two values collide modulo a hidden factor.

```python
def pollard_rho_factor(N: int, rng: random.Random):
    if N % 2 == 0:
        return 2, 1
    ops = 0
    while True:
        y, c, m = rng.randrange(1, N), rng.randrange(1, N), 128
        g, r, q = 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % N
            ops += r
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % N
                    q = q * abs(x - y) % N
                ops += min(m, r - k)
                g = math.gcd(q, N)
                k += m
            r *= 2
        if g == N:
            while True:
                ys = (ys * ys + c) % N
                ops += 1
                g = math.gcd(abs(x - ys), N)
                if g > 1:
                    break
        if g != N:
            return g, ops
```

Adding one bit doubles `N`, so a `sqrt(N)` algorithm adds 0.5 to `log2(seconds)` per bit. Trial division took about 5 seconds at 52 bits (measured slope 0.49 vs 0.5 theory). Pollard's rho scales like `N^(1/4)` and took about 35 seconds at 96 bits (measured slope 0.27 vs 0.25 theory). Extending that 0.27 empirical fit to RSA-2048 lands near `10^152` years on one core; even the cleaner theoretical `N^(1/4)` scaling needs around `2^512` operations, still well over `10^140` years.

![Log10 factoring seconds versus bit size for trial division, Pollard rho, and the general number field sieve anchored at RSA-250](../figures/fig3_factoring.png)
*Factoring time against key size. Measured medians sit at the bottom left; dashed lines extrapolate trial division and Pollard's rho, while the green curve scales the General Number Field Sieve from the 2020 RSA-250 record (star).*

Serious factoring uses the General Number Field Sieve (GNFS), which bends far below Pollard's rho. Anchoring GNFS to the 2020 RSA-250 record (250 decimal digits, 829 bits, 2,700 CPU core-years) puts RSA-2048 at `6.3 x 10^14` core-years. That matches the `6.39 x 10^14` core-year estimate published alongside Cognition's September 2026 RSA-260 record (862 bits), where a GPU siever written by coding agents cut sieving cost by a claimed 10x. Even a 10x engineering speedup only nudges the curve down by one order of magnitude on a log10 plot. On one core, GNFS crosses the age of the universe around 1,500 bits.

## What the agencies and labs flagged

If RSA-2048 is fine, why did the NSA tell National Security System operators to speed up their exit from legacy public-key crypto?

Line up the December statements and one family of algorithms stands out. The December 2 ONCD/NSA/CISA statement says AI models solved previously unsolved math problems and disclosed discoveries impacting "the security of some cryptography currently in use", while stressing they "do not present an immediate and widespread threat to that cryptography". The accompanying NSA advisory tells agencies to inventory algorithms outside its approved suite (CNSA 1.0/2.0), specifically flagging "elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA", while still allowing P-384 or RSA-3072 as interim stopgap roots.

Three days later, Anthropic and OpenAI confirmed that researchers at both labs independently found weaknesses in the math behind internet cryptography, and stated that NIST's post-quantum standards are unaffected. Neither lab named the algorithm. Separate reporting in the *Financial Times* (December 3) said RSA-2048 was untouched, and *The New York Times* (December 7) reported that Anthropic used AI to find vulnerabilities in elliptic-curve cryptography. Cryptographer Filippo Valsorda drew the same inference on December 2 from the NSA's carve-out alone: if P-384 and RSA stay on the stopgap list while 256-bit curves (P-256, X25519, Ed25519) get flagged, the likely target is a classical (non-quantum) attack weakening 256-bit curves.

Until a paper appears, that target stays an informed guess. What we can check in code right now is how elliptic-curve security works and what happens when you chip away at its bit strength.

## Elliptic curves in one picture

Over real numbers, `y^2 = x^3 + ax + b` draws a smooth curve (an open branch, or an oval plus an open branch). You add two points `P` and `Q` by drawing a line through them, finding the third intersection, and flipping it across the x-axis. A special "point at infinity" `O` acts as zero.

Over integers modulo a prime `p`, that curve shatters into a symmetric cloud of dots mirrored around `p / 2`. The same slope arithmetic still works once you swap division for a modular inverse. Adding a starting point `G` to itself `k` times gives `Q = kG`. Using double-and-add (`G, 2G, 4G, ...` guided by the bits of `k`), computing `kG` for a 256-bit secret takes a few hundred additions. Going backward, recovering `k` from `G` and `Q`, is the Elliptic Curve Discrete Logarithm Problem (ECDLP).

```python
O = None  # point at infinity

@dataclass(frozen=True)
class Curve:
    p: int
    a: int
    b: int

    def add(self, P, Q):
        if P is O:
            return Q
        if Q is O:
            return P
        p = self.p
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2) % p == 0:
                return O
            lam = (3 * x1 * x1 + self.a) * pow(2 * y1, -1, p) % p
        else:
            lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
        x3 = (lam * lam - x1 - x2) % p
        return (x3, (lam * (x1 - x3) - y1) % p)
```

Here are all 408 affine points (409 counting `O`) of `y^2 = x^3 + 11x + 236 mod 433`, with arrows tracing `G = (181, 393)` through `6G`. Since 409 is prime, every non-zero point generates the entire group.

![Scatter plot of 408 affine points on y^2 = x^3 + 11x + 236 mod 433 with arrows jumping from G to 6G](../figures/fig4_curve_points.png)
*All 408 affine points of `y^2 = x^3 + 11x + 236 mod 433` (409 counting `O`). The orange arrows trace `G` through `6G`, bouncing across the grid with no visible direction.*

Looking at `6G`, nothing tells you it sits six hops from `G` instead of three hundred. On a 256-bit curve like P-256, that cloud holds roughly `2^256` points spread across a `2^256`-by-`2^256` grid.

## Breaking toy curves on a laptop

General prime-order elliptic curves (outside special weak families) have no known sub-exponential classical attack. The best published methods take `O(sqrt(n))` point additions, where `n` is the prime group order. That is why a 256-bit curve buys roughly 128 bits of classical security (`~2^128` operations), while RSA needs 3072 bits for the same bar (NIST SP 800-57 Part 1 rates RSA-2048 at 112 bits).

I implemented both textbook `sqrt(n)` attacks in `toycrypto/attacks.py` and ran them on random prime-order curves in 4-bit steps: 16 to 40 bits for baby-step giant-step (56 runs) and up to 48 bits for Pollard's rho (72 runs), 8 keys per size, recovering the secret in all 128 runs.

Baby-step giant-step (BSGS) splits `k = i*m + j` with `m = floor(sqrt(n)) + 1`, caches all baby steps `jG` in a hash table, and steps backward from `Q` by `mG` until `Q - i(mG) = jG` matches. It averages about `1.5 sqrt(n)` additions, yet it has to store `sqrt(n)` points in RAM. At 40 bits my Python dict hit around a million entries (up to 1.01 million), so I stopped BSGS there.

Pollard's rho trades extra additions for constant memory. Two walkers, a tortoise and a hare, pick from 20 precomputed steps `c_i*G + d_i*Q` based on `x mod 20`. By the birthday paradox, a random walk repeats after roughly `sqrt(pi * n / 2)` states; Floyd's tortoise-and-hare loop pays 3 additions per iteration to spot the collision, averaging around `3.1 sqrt(n)` additions. Once they meet at `a1*G + b1*Q = a2*G + b2*Q`, substituting `Q = kG` solves directly for `k = (a2 - a1) / (b1 - b2) mod n` whenever `b1 != b2 (mod n)`.

```python
def pollard_rho_ecdlp(E: Curve, G, Q, n: int, rng: random.Random, branches: int = 20):
    while True:
        cs = [rng.randrange(n) for _ in range(branches)]
        ds = [rng.randrange(n) for _ in range(branches)]
        Ms = [E.add(E.mul(c, G), E.mul(d, Q)) for c, d in zip(cs, ds)]

        def step(X, a, b):
            i = 0 if X is O else X[0] % branches
            return E.add(X, Ms[i]), (a + cs[i]) % n, (b + ds[i]) % n

        a0, b0 = rng.randrange(n), rng.randrange(n)
        X = E.add(E.mul(a0, G), E.mul(b0, Q))
        tort = hare = (X, a0, b0)
        ops = 0
        while True:
            tort = step(*tort)
            hare = step(*step(*hare))
            ops += 3
            if tort[0] == hare[0]:
                break
        _, a1, b1 = tort
        _, a2, b2 = hare
        db = (b1 - b2) % n
        if db == 0:
            continue
        return (a2 - a1) * pow(db, -1, n) % n, ops
```

Early runs showed why wall-clock times on a hybrid laptop are noisy. My i7-13620H mixes 6 performance cores and 4 efficiency cores (16 threads), so under parallel load per-process speed bounced between 112k and 314k additions per second (316k alone on one core, 2.6 million across all 16 threads). Counting point additions directly removed that jitter completely.

![Log2 point additions and seconds versus curve bit size for baby-step giant-step and Pollard rho](../figures/fig5_ecdlp.png)
*ECDLP attack cost from 16 to 48 bits (8 keys per size, medians marked). Point additions double every ~1.9 bits (slope 0.52 for Pollard's rho, 0.51 for BSGS).*

At 48 bits, Pollard's rho took a median of 44.7 million point additions: about 2.4 minutes at my isolated single-core rate of 316k additions/s (6.5 minutes under parallel load). The fitted slopes land at 0.52 for Pollard's rho and 0.51 for BSGS, right on top of the theoretical 0.5. Every 2 extra bits of curve size double the work.

## What "weaker" means in bits

With a 0.5 slope, shaving bits off a key changes an attacker's bill fast. Take my laptop's full-machine rate of 2.6 million operations per second and plot how many years `2^b` generic operations take across security levels, from `2^64` (~225,000 years on this laptop, reachable for a well-funded cluster) up to P-384 at `2^192` (~`7.6 x 10^43` years).

![Horizontal bar chart of log10 years on a laptop for 2^64 through 2^192 operations, with P-256 in orange](../figures/fig6_security_margin.png)
*Time to run `2^b` generic operations at 2.6 million ops/s (rounded to the nearest power of 10; RSA-2048 sits at 112 bits per NIST SP 800-57 Part 1). Faster C or ASIC hardware shifts every bar left by the same constant without changing the gaps.*

Focus on the gaps between the bars. Every 10 bits removed from the exponent cuts the attacker's cost by roughly 1,000x.

That explains how the December statements can say a discovery impacts live cryptography while posing no immediate widespread threat. If an undisclosed classical attack drops P-256 from `2^128` to `2^100`, nobody is decrypting TLS traffic tomorrow, yet the margin has shrunk by 268 million (`2^28`) and long-term timelines tighten fast. If it drops near `2^70` or `2^64`, high-value keys enter reach for large clusters. Meanwhile P-384 sits at `2^192`: assuming the attack removes a bounded number of bits or lowers the exponent while staying exponential (unlike a sub-exponential sieve), P-384 remains far above the danger line, which is why the NSA left it on the interim list.

## One quick detour: why the November lattice papers are separate

One more headline muddied the water: on November 30, Anthropic published four papers describing a quantum attack on some versions of structured lattices (Ring-LWE and Module-LWE), the family behind NIST's post-quantum standards ML-KEM and ML-DSA.

The Cryptographic Intelligence Research Group (CIRG), briefed on November 16, noted on November 30 that those standards remain safe. The attack is quantum, improves scaling asymptotically in the ring degree `n` (while ML-KEM fixes `n = 256` and scales security by stacking `k` blocks), and needs "galactic" resources at standard sizes: even `2^1000` quantum operations is far below its cost for ML-KEM-512. Cloudflare reiterated on December 1 that post-quantum crypto is safe, and in a December 3 update moved its own full transition deadline up from 2029 to 2027.

Lattice schemes rely on Learning With Errors (LWE): hiding a linear system `b = A*s + e mod q` under small random noise `e`. Encryption sums a random subset `r` of rows from `(A, b)` and adds `q // 2` for a `1` bit; subtracting `u @ s` cancels `r @ A @ s`, leaving only the summed noise plus `0` or `q // 2`.

```python
def keygen(n=64, m=256, q=3329, sigma=1.0, rng=None):
    rng = rng or np.random.default_rng()
    s = rng.integers(0, q, n)
    A = rng.integers(0, q, (m, n))
    e = np.rint(rng.normal(0, sigma, m)).astype(np.int64)
    b = (A @ s + e) % q
    return (A, b, q), (s, q)

def encrypt(pk, bit: int, rng=None):
    rng = rng or np.random.default_rng()
    A, b, q = pk
    r = rng.integers(0, 2, A.shape[0])
    return (r @ A) % q, (r @ b + bit * (q // 2)) % q

def decrypt(sk, ct) -> int:
    s, q = sk
    u, v = ct
    d = (v - u @ s) % q
    return int(q // 4 < d < 3 * q // 4)
```

Using ML-KEM's modulus `q = 3329` at toy size (`n = 64, m = 256`) over 2,000 encrypted bits per noise level, decryption stayed error-free up to `sigma = 16`, then slipped at `sigma = 24` (0.25% errors) and `sigma = 32` (1.7%). Real schemes balance right in the middle: enough noise to block lattice reduction, small enough to decrypt cleanly.

## Where this stops

My code uses simple `(x, y)` coordinates with a slow modular inverse on every addition, runs in pure Python on one laptop, and stops at 96-bit semiprimes and 48-bit curves. Real cryptanalysis avoids those inversions with projective coordinates, runs C or GPU kernels, and parallelizes Pollard's rho across machines using distinguished stopping points. All of that shifts the constant factor, without changing the scaling exponents measured here.

The real unknown is the unpublished math itself. Until the labs or agencies disclose the attack's complexity, we do not know how far left P-256 shifts on the security-margin chart.

All code, unit tests, raw measurements, and figure scripts are in the repository: [github.com/feal-ca/toycrypto](https://github.com/feal-ca/toycrypto).
