# toycrypto

Pure-Python textbook implementations of RSA factoring, elliptic-curve discrete logarithm (ECDLP) attacks, and toy Learning With Errors (LWE) encryption, built to measure cryptographic security margins on a laptop.

## What is inside

- `toycrypto/numth.py` — Miller-Rabin primality testing (12 fixed bases) and random prime/semiprime generation.
- `toycrypto/ecc.py` — Affine elliptic-curve arithmetic over $\mathbb{F}_p$, Tonelli-Shanks modular square roots, and prime-order curve sampling via Hasse's interval.
- `toycrypto/attacks.py` — Trial division, Pollard's rho (Brent) for factoring, baby-step giant-step (BSGS), and Pollard's rho (Floyd) for ECDLP.
- `toycrypto/lwe.py` — Toy Regev-style LWE single-bit encryption (`q = 3329`).
- `experiments/run.py` — Benchmarks factoring (20–96 bits), ECDLP (16–48 bits), and toy LWE noise sweeps.
- `experiments/throughput.py` — Measures single-core and multi-core point-addition throughput.
- `figures/make_figures.py` — Generates the scaling plots and `RESULTS.json` from `data/`.

## Reproduce

```bash
python3 -m unittest               # 9 unit tests
python3 -m experiments.run        # full sweep (~10 min on CPU)
python3 -m experiments.throughput # throughput benchmark (~40 s)
python3 -m figures.make_figures   # rebuild figures/ and RESULTS.json
```

Everything here uses textbook algorithms on toy key sizes for educational purposes. Do not use this code for real cryptography.
