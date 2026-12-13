<!--
Target: ~11 minutes (~2,400-2,600 prose words, code excluded).
Primary keyword: AI Riemann hypothesis proof RSA / elliptic curve cryptography python attack.
Secondary: Pollard rho ECDLP python, NSA post-quantum advisory 2026, 256-bit elliptic curve security margin, toy LWE python.

Publishing metadata
  Title (recommended): An AI-Assisted Riemann Hypothesis Proof Doesn't Break RSA, Even as the NSA Flags Elliptic Curves
  Subtitle: Running textbook factoring and 48-bit elliptic-curve attacks in pure Python to measure the security margin on 256-bit keys
  SEO title (<=60): AI Riemann Proof, RSA, and NSA Elliptic-Curve Warning
  Meta description (<=155): Run factoring and 48-bit Pollard rho curve attacks in Python to see why the AI Riemann proof leaves RSA-2048 intact and what the NSA warning means.
  Tags: Cryptography, Python, Mathematics, Cybersecurity, Data Science
  Hero image: ../figures/hero.jpg (no text, 16:9)

Trace note: All experimental numbers trace to RESULTS.json, RESULTS.md, and data/*.csv,
produced by experiments/run.py and experiments/throughput.py on toycrypto/ (9 unit tests passing).
Historical and news facts trace to FACTS.md and NIST SP 800-57 Part 1.
Moments used: #1 (intro), #2 (Riemann/Miller-Rabin aside), #3 (BSGS memory limit at 40 bits),
#4 (hybrid CPU jitter & operation counts), #5 (RSA-260 10x speedup vs GNFS wall), #6 (unpublished exponent / verdict).
-->

# An AI-Assisted Riemann Hypothesis Proof Doesn't Break RSA, Even as the NSA Flags Elliptic Curves

### Running textbook factoring and 48-bit elliptic-curve attacks in pure Python to measure the security margin on 256-bit keys

![Flat editorial illustration of a dense symmetric cloud of brass and ivory elliptic-curve points on a midnight-navy blueprint grid, with an orange arrowed path hopping across seven points into a flat brass pin-tumbler circle](../figures/hero.jpg)
*Points on an elliptic curve over a finite field look like a symmetric cloud of dots. Walking forward along them is cheap; reversing the walk is the hard problem behind modern TLS and SSH keys.*

Three headlines landed on top of each other between November 20 and December 5, 2026. First, Levent Alpöge at Anthropic, working with Claude, posted what he described as a formal proof in the Lean theorem prover of the Riemann Hypothesis and the Generalized Riemann Hypothesis for Dirichlet L-functions, machine-checked by independent checkers including the Lean Focused Research Organization (Lean FRO) and Andrew Sutherland at MIT (human peer review is still pending).

Less than two weeks later, on December 2, US cyber agencies (ONCD, NSA, and CISA) issued a joint statement saying that American AI companies had disclosed math discoveries affecting cryptography currently in use, paired with an NSA advisory urging an immediate move to post-quantum standards. Three days after that, Anthropic and OpenAI jointly confirmed that both labs had independently found mathematical weaknesses in widely used cryptography, without naming which algorithm.

The public reaction mashed those stories together. Searches linking the Riemann Hypothesis to RSA jumped overnight, with people asking whether proving a 167-year-old theorem about prime numbers had just broken internet encryption.

No. Proving the Riemann Hypothesis does not speed up factoring, so RSA-2048 is untouched by it. The agencies' warning points somewhere else: at elliptic-curve cryptography, the math behind most modern TLS connections, SSH keys, and cryptocurrency wallets.

Because the labs have not published the attack, nobody outside the disclosure knows how big the dent is. To see what a weaker curve means in practice, I wrote textbook factoring and elliptic-curve attacks in pure Python, ran them on my laptop up to 96-bit RSA-style numbers (products of two primes) and 48-bit curves, and used the measured slopes to see what happens when an attacker shaves bits off a 256-bit key.

## Why the Riemann proof leaves RSA alone

RSA rests on a simple asymmetry. Multiplying two large primes `p` and `q` to get `N = p * q` takes microseconds. Starting from `N` and recovering `p` and `q` is slow.

The Riemann Hypothesis is about primes, which is why people assume it helps with factoring. It gives a worst-case bound on how closely the count of primes up to `x` tracks a smooth estimate for all large `x` (bounding the fluctuation to `O(sqrt(x) log x)`). Knowing roughly how common primes are near `10^308` (the size of a 1024-bit factor of a 2048-bit `N`) tells you almost nothing about which two specific primes divide a given `N`.

There is one place where the Generalized Riemann Hypothesis (GRH) for Dirichlet L-functions touches cryptography: primality testing. Miller's deterministic primality test assumed GRH, so a proof turns its status from conditional to proven. In practice, nobody will switch. As mathematicians Carl Pomerance and Eric Bach told *Scientific American* on November 24, everyone already runs the randomized Miller-Rabin test, which is faster and accurate enough. My own prime generator in `toycrypto/numth.py` runs Miller-Rabin with 12 fixed bases (which is exact for every integer below `3.3e24`). Proving GRH did not change a line of it or shave a microsecond off its runtime.

To see the factoring wall directly, I timed two textbook algorithms on random balanced semiprimes (two primes of equal bit length) in 4-bit steps: trial division from 20 to 52 bits, and Pollard's rho with Brent's cycle-finding from 20 to 96 bits, taking the median of 8 single-process runs per size on an Intel i7-13620H laptop. Trial division simply checks odd divisors up to `sqrt(N)`. Pollard's rho iterates a pseudo-random polynomial `y = (y^2 + c) mod N`, batches differences modulo `N` every 128 steps, and takes a `gcd` to catch when two states collide modulo a hidden factor `p`.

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

Since adding 1 bit doubles `N`, a `sqrt(N)` algorithm adds 0.5 to `log2(seconds)` per bit. Trial division took about 5 seconds at 52 bits with a measured slope of 0.49 log2 seconds per bit, right on the theoretical 0.5. Pollard's rho scales like `N^(1/4)` and took about 35 seconds at 96 bits, with a measured slope of 0.27 against 0.25 theory. Extending that empirical 0.27 wall-clock fit to RSA-2048 lands near `10^152` years on one core (even the cleaner theoretical `N^(1/4)` scaling requires around `2^512` operations, well over `10^140` years).

![Log10 factoring seconds versus bit size for trial division, Pollard rho, and the general number field sieve anchored at RSA-250](../figures/fig3_factoring.png)
*Factoring time against key size. Measured medians sit at the bottom left; dashed lines extrapolate trial division and Pollard's rho, while the green curve scales the General Number Field Sieve from the 2020 RSA-250 record (star).*

Real factoring records use the General Number Field Sieve (GNFS), which grows sub-exponentially and bends far below Pollard's rho. Anchoring the standard GNFS formula to the 2020 RSA-250 record (250 decimal digits, 829 bits, 2,700 CPU core-years) puts RSA-2048 at `6.3 x 10^14` core-years. That agrees with the `6.39 x 10^14` core-year estimate published alongside the September 2026 RSA-260 record (260 digits, 862 bits), where Eric Lu at Cognition used a GPU lattice siever written by coding agents at a claimed 10x lower cost (both estimates anchor GNFS scaling to RSA-250). Even a 10x engineering speedup shifts the curve down by one order of magnitude on this log10 scale without bending it. On a single core, GNFS crosses the age of the universe around 1,500 bits.

## What the agencies and labs flagged

If RSA-2048 is fine, why did the NSA tell National Security System operators to accelerate their exit from legacy public-key algorithms immediately?

Put the December statements next to each other and one group of algorithms stands out. The December 2 ONCD/NSA/CISA joint statement notes that frontier AI models have solved previously unsolved math problems and that US AI companies disclosed discoveries impacting "the security of some cryptography currently in use", while stressing that recent advances "do not present an immediate and widespread threat to that cryptography". The accompanying NSA advisory, *Immediate Actions to Push Toward Post-Quantum*, tells agencies to inventory algorithms outside the NSA's approved algorithm suite (CNSA 1.0/2.0): "(e.g., DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated Diffie-Hellman groups, pairing-based cryptography)". In plain terms, the inventory catches standard 256-bit elliptic curves used for key exchange (ECDH) and signatures (ECDSA, EdDSA), while allowing 384-bit curves (P-384) or RSA-3072 as interim stopgap roots.

On December 5, Anthropic and OpenAI confirmed that researchers at both labs independently found weaknesses in the underlying math of internet cryptography, and stated that NIST's post-quantum standards are unaffected. They also noted this work is separate from Anthropic's November 30 quantum research on lattice encryption, covered below. Neither lab named the algorithm. Separate anonymous-source reporting from the *Financial Times* (December 3) said RSA-2048 was unaffected, and *The New York Times* (December 7) reported that Anthropic used AI to find vulnerabilities in elliptic-curve cryptography. Cryptographer Filippo Valsorda reached the same inference on December 2 from the NSA's carve-out alone: if P-384 and RSA survive as stopgaps while 256-bit curves (P-256, X25519, Ed25519) are flagged, the likely target is a classical (non-quantum) attack that weakens 256-bit elliptic curves.

Until a paper appears, that target is an informed guess. What we can measure directly is how elliptic-curve security scales and what happens when its effective bit strength drops.

## Elliptic curves in one picture

Over real numbers, an elliptic curve `y^2 = x^3 + ax + b` is a smooth continuous curve (either an open branch or an oval plus an open branch). Adding two points `P` and `Q` means drawing a line through them, finding the third intersection with the curve, and reflecting it across the x-axis; a special "point at infinity" `O` acts as zero.

Over a prime field `F_p` (integers modulo a prime `p`), the curve shatters into a cloud of discrete points mirrored top to bottom around `p / 2`. The same algebraic slope formula still works, replacing division with a modular inverse. Repeatedly adding a generator point `G` to itself `k` times gives `Q = kG`. Using double-and-add (`G, 2G, 4G, ...` guided by the bits of `k`), computing `kG` for a 256-bit secret `k` takes only a few hundred point additions. Going backwards, finding `k` given `G` and `Q`, is the Elliptic Curve Discrete Logarithm Problem (ECDLP).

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

I plotted all 408 affine points (409 counting the point at infinity `O`) of a small prime-order curve, `y^2 = x^3 + 11x + 236 mod 433`, and traced the first six multiples of `G = (181, 393)`. Because 409 is prime, every non-zero point generates the entire group.

![Scatter plot of 408 affine points on y^2 = x^3 + 11x + 236 mod 433 with arrows jumping from G to 6G](../figures/fig4_curve_points.png)
*All 408 affine points of `y^2 = x^3 + 11x + 236 mod 433` (409 total counting `O`). The orange arrows trace `G` through `6G`. Each step is cheap, and the path bounces across the grid with no visible direction.*

Looking at `6G`, there is no visual clue that it sits six hops from `G` instead of three hundred. For a 256-bit curve like P-256, the curve has roughly `2^256` points on a `2^256`-by-`2^256` grid.

## Breaking toy curves on a laptop

Unlike factoring, where the number field sieve exploits the structure of integers, general prime-order elliptic curves (excluding special weak families) have no known sub-exponential classical attack. The best published classical algorithms run in `O(sqrt(n))` point additions, where `n` is the prime group order (the total number of points on the curve, or its largest prime factor). That is why a 256-bit elliptic curve provides roughly 128 bits of classical security (an attack needs around `2^128` operations), whereas RSA needs 3072 bits to reach the same 128-bit bar (NIST SP 800-57 Part 1 rates RSA-2048 at 112 bits).

I implemented both standard `sqrt(n)` attacks in `toycrypto/attacks.py` and ran them on random prime-order curves in 4-bit steps, from 16 to 40 bits for baby-step giant-step (56 runs) and up to 48 bits for Pollard's rho (72 runs), 8 random keys per size, recovering the key in all 128 runs.

Baby-step giant-step (BSGS) writes `k = i*m + j` with `m = floor(sqrt(n)) + 1`, stores all baby steps `jG` in a hash table, and steps backward from `Q` by `mG` until `Q - i(mG) = jG` hits a match. It is deterministic and takes around `1.5 sqrt(n)` additions on average, yet it must store `sqrt(n)` points in RAM. At 40 bits that table held around a million entries (up to 1.01 million) in a Python dict, so I stopped BSGS there.

Pollard's rho trades extra point additions for constant memory. Two walkers, a tortoise and a hare, take deterministic pseudo-random hops by selecting among 20 precomputed steps of the form `c_i*G + d_i*Q` indexed by `x mod 20`. By the birthday paradox, a random walk repeats after roughly `sqrt(pi * n / 2)` states; Floyd's tortoise-and-hare loop pays 3 point additions per iteration to detect the collision in constant memory, landing near `3.1 sqrt(n)` point additions overall. When the walkers meet at `a1*G + b1*Q = a2*G + b2*Q`, substituting `Q = kG` gives `(b1 - b2) k = a2 - a1 (mod n)`, which solves directly for `k` provided `b1 != b2 (mod n)`.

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

Early runs showed why wall-clock timings on a modern laptop are noisy. My i7-13620H mixes 6 performance cores and 4 efficiency cores (16 hardware threads), and other tasks were running alongside the sweep. Under full 16-thread load, per-process throughput bounced between 112k and 314k point additions per second (316k alone on one performance core, 2.6 million across all 16 threads). Counting point additions directly removed the hardware jitter completely.

![Log2 point additions and seconds versus curve bit size for baby-step giant-step and Pollard rho](../figures/fig5_ecdlp.png)
*ECDLP attack cost from 16 to 48 bits (8 random keys per size, medians marked). Point additions double every ~1.9 bits (measured slope 0.52 for Pollard's rho, 0.51 for BSGS).*

At 48 bits, Pollard's rho needed a median of 44.7 million point additions, about 2.4 minutes at the isolated single-core rate of 316k additions per second (the wall-clock median under parallel load was 6.5 minutes). The fitted slope is 0.52 log2 operations per bit for Pollard's rho and 0.51 for BSGS, sitting right on top of the theoretical `0.5` (`sqrt(n)`). Every extra 2 bits of curve size doubles the work.

## What "weaker" means in bits

With a 0.5 slope, shaving bits off a key changes the attacker's cost fast. Take my laptop's measured full-machine rate of 2.6 million point additions per second and ask how many years it takes to run `2^b` generic operations at different security levels. Optimized C or custom ASICs running across thousands of machines are orders of magnitude faster than pure Python, which shifts every number below down by the same constant factor while leaving the relative gaps untouched.

| Security level | Years on this laptop (2.6M ops/s) | Reference |
|---|---|---|
| `2^64` | ~225,000 | Reachable for a well-funded cluster |
| `2^80` | ~1.5 x 10^10 | Roughly the age of the universe on this laptop |
| `2^100` | ~1.5 x 10^16 | Still out of reach today |
| `2^112` | ~6.3 x 10^19 | RSA-2048 (NIST SP 800-57 Part 1) |
| `2^128` | ~4.1 x 10^24 | P-256 under generic attacks |
| `2^192` | ~7.6 x 10^43 | P-384 |

![Horizontal bar chart of log10 years on a laptop for 2^64 through 2^192 operations, with P-256 in orange](../figures/fig6_security_margin.png)
*Time to run `2^b` generic operations (benchmarked at this laptop's 2.6 million EC additions/s rate, rounded to the nearest power of 10). Faster hardware shifts every bar left by the same constant without changing the gaps.*

Focus on the gaps between the bars. Every 10 bits removed from the exponent cuts the attacker's cost by roughly 1,000x.

This is why the December statements can simultaneously say "impacts cryptography currently in use" and "do not present an immediate and widespread threat". If an undisclosed classical algorithm drops a 256-bit curve from `2^128` to `2^100`, nobody is breaking TLS traffic tomorrow, yet the safety margin has shrunk by a factor of 268 million (`2^28`) and long-term timelines compress fast. If it drops to `2^70` or `2^64`, high-value keys become realistic targets for large clusters. Meanwhile, P-384 sits at `2^192`: assuming the undisclosed attack drops a bounded number of bits or lowers the exponent while keeping exponential scaling (unlike a sub-exponential sieve), P-384 stays far above the danger line, which explains why the NSA kept P-384 on its interim list.

## Why post-quantum lattices are a separate story

One more piece of November news caused confusion: on November 30, Anthropic published four papers describing a quantum attack on some versions of structured lattices (Ring-LWE and Module-LWE), the family behind NIST's post-quantum standards ML-KEM and ML-DSA.

The Cryptographic Intelligence Research Group (CIRG), which received the findings on November 16, published an assessment on November 30 explaining why those standards remain safe. The attack is quantum, improves scaling asymptotically in the polynomial ring degree `n` (while ML-KEM and ML-DSA fix `n = 256` and scale security by stacking `k` blocks), and requires "galactic" resources at standard parameters: even `2^1000` quantum operations is far below its cost for ML-KEM-512. Cloudflare reiterated on December 1 that post-quantum cryptography is safe, and in a December 3 update pulled its own full transition deadline forward from 2029 to 2027.

Lattice encryption bets on a completely different hard problem than factoring or elliptic curves: Learning With Errors (LWE), where a linear system `b = A*s + e mod q` is masked by small random noise `e`. Without `e`, Gaussian elimination recovers the secret `s` immediately. Encryption sums a random subset `r` of rows from `(A, b)` and adds `q // 2` for a `1` bit; subtracting `u @ s` cancels `r @ A @ s`, leaving only the summed noise plus `0` or `q // 2`.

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

Using ML-KEM's modulus `q = 3329` at toy size (`n = 64, m = 256`) over 2,000 encrypted bits per noise level, decryption stayed error-free up to `sigma = 16`, then began slipping at `sigma = 24` (0.25% errors) and `sigma = 32` (1.7%). Real schemes sit carefully in the middle: enough noise to block lattice reduction, small enough that decryption stays reliable.

## What to check on Monday

Nobody outside the disclosure has seen the elliptic-curve attack's exponent yet. If you maintain production systems, four checks are worth running now:

1. Inventory where you use 256-bit curves (P-256, X25519, Ed25519) across TLS certificates, SSH keys, JWT signing, and code-signing pipelines.
2. Check whether your TLS terminator and client libraries already negotiate hybrid post-quantum key exchange (combining X25519 with ML-KEM-768 per RFC 10024, so an attacker must break both). Recent versions of OpenSSL, BoringSSL, Go, and major CDNs already support it.
3. If you need a classical interim option for long-lived roots or signatures where post-quantum support is missing, follow the NSA advisory and look at P-384 or RSA-3072.
4. Keep using audited libraries. Never roll custom curve arithmetic or LWE parameters outside toy scripts.

## Where this stops

My experiments use simple `(x, y)` coordinates that pay a slow modular inverse on every addition, run in pure Python on a single laptop, and stop at 96-bit semiprimes and 48-bit curves. Real cryptanalysis avoids those inversions using projective coordinates, runs vectorized C or GPU kernels, and parallelizes Pollard's rho across machines via distinguished stopping points, moving the constant factor by several orders of magnitude. None of them change the scaling exponents measured here.

The bigger unknown is the unpublished math itself. Until the labs or agencies disclose the attack's complexity, we do not know how far left P-256 shifts on the security-margin chart.

All code, unit tests, raw measurements, and figure scripts are in the repository: [github.com/feal-ca/toycrypto](https://github.com/feal-ca/toycrypto).
