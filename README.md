# Curve25519 (`GF(2^255 - 19)`) and secp256k1 (`GF(2^256 - 2^32 - 977)`) Zero-NOT Prime-Field Boolean Circuits (20 Circuits)

Twenty verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing exact canonical prime-field arithmetic (`ModAdd`, `ModSub`, `ModNeg`, `ModSqr`, `ModMul`, mapping canonical inputs `[0, p - 1]` to canonical outputs `[0, p - 1]`) for the two premier 255/256-bit elliptic-curve prime fields used in TLS 1.3, Ed25519/X25519, Bitcoin/Ethereum, MPC/threshold wallets, and zero-knowledge proofs:

- **Curve25519 / Ed25519 (`p = 2^255 - 19`, 255-bit):**
  - `c25519_add`: **`764` AND** (`min_and`) and **`AD = 10`, `GD = 22`** (`min_ad`, `4,180` AND).
  - `c25519_sub`: **`762` AND** (`min_and`) and **`AD = 10`, `GD = 23`** (`min_ad`, `4,304` AND).
  - `c25519_neg`: **`761` AND** (`min_and`) and **`AD = 9`, `GD = 19`** (`min_ad`, `2,021` AND).
  - `c25519_sqr`: **`33,041` AND** (`min_and`, recursive Karatsuba squaring) and **`AD = 39`, `GD = 89`** (`min_ad`, `71,262` AND, carry-save symmetric Wallace + carry-save `2^255 - 19` reduction).
  - `c25519_mul`: **`57,205` AND** (`min_and`, 4-level Karatsuba + 1-adder sparse reduction) and **`AD = 40`, `GD = 94`** (`min_ad`, `136,621` AND, carry-save Wallace + carry-save `2^255 - 19` reduction).
- **secp256k1 (`p = 2^256 - 2^32 - 977`, 256-bit):**
  - `secp256k1_add`: **`767` AND** (`min_and`) and **`AD = 10`, `GD = 22`** (`min_ad`, `4,214` AND).
  - `secp256k1_sub`: **`765` AND** (`min_and`) and **`AD = 10`, `GD = 23`** (`min_ad`, `4,327` AND).
  - `secp256k1_neg`: **`761` AND** (`min_and`) and **`AD = 9`, `GD = 19`** (`min_ad`, `2,032` AND).
  - `secp256k1_sqr`: **`34,582` AND** (`min_and`, recursive Karatsuba squaring) and **`AD = 46`, `GD = 109`** (`min_ad`, `75,429` AND).
  - `secp256k1_mul`: **`58,750` AND** (`min_and`, 4-level Karatsuba + 1-adder sparse reduction) and **`AD = 48`, `GD = 113`** (`min_ad`, `141,296` AND).

## Complete Circuit Table

All metrics below are computed directly from `circuits/index.json` (`0` NOT gates and `0` dead gates in every circuit):

| Circuit | I/O Bits | `#AND` | `AD` | Total Gates | `GD` |
| --- | :---: | ---: | ---: | ---: | ---: |
| `c25519_add_min_and` | `510 -> 255` | **`764`** | **`257`** | `3,054` | `769` |
| `c25519_add_min_ad` | `510 -> 255` | **`4,180`** | **`10`** | `7,736` | `22` |
| `c25519_sub_min_and` | `510 -> 255` | **`762`** | **`256`** | `3,301` | `767` |
| `c25519_sub_min_ad` | `510 -> 255` | **`4,304`** | **`10`** | `9,118` | `23` |
| `c25519_neg_min_and` | `255 -> 255` | **`761`** | **`253`** | `2,029` | `759` |
| `c25519_neg_min_ad` | `255 -> 255` | **`2,021`** | **`9`** | `4,046` | `19` |
| `c25519_sqr_min_and` | `255 -> 255` | **`33,041`** | **`766`** | `115,401` | `2,310` |
| `c25519_sqr_min_ad` | `255 -> 255` | **`71,262`** | **`39`** | `208,544` | `89` |
| `c25519_mul_min_and` | `510 -> 255` | **`57,205`** | **`767`** | `195,539` | `2,316` |
| `c25519_mul_min_ad` | `510 -> 255` | **`136,621`** | **`40`** | `403,772` | `94` |
| `secp256k1_add_min_and` | `512 -> 256` | **`767`** | **`258`** | `3,070` | `772` |
| `secp256k1_add_min_ad` | `512 -> 256` | **`4,214`** | **`10`** | `7,804` | `22` |
| `secp256k1_sub_min_and` | `512 -> 256` | **`765`** | **`257`** | `3,310` | `770` |
| `secp256k1_sub_min_ad` | `512 -> 256` | **`4,327`** | **`10`** | `9,143` | `23` |
| `secp256k1_neg_min_and` | `256 -> 256` | **`761`** | **`251`** | `2,027` | `753` |
| `secp256k1_neg_min_ad` | `256 -> 256` | **`2,032`** | **`9`** | `4,057` | `19` |
| `secp256k1_sqr_min_and` | `256 -> 256` | **`34,582`** | **`769`** | `122,193` | `2,326` |
| `secp256k1_sqr_min_ad` | `256 -> 256` | **`75,429`** | **`46`** | `223,310` | `109` |
| `secp256k1_mul_min_and` | `512 -> 256` | **`58,750`** | **`770`** | `202,360` | `2,332` |
| `secp256k1_mul_min_ad` | `512 -> 256` | **`141,296`** | **`48`** | `420,067` | `113` |

> **I/O convention:** All field elements are represented as canonical unsigned LSB-first binary integers in `[0, p - 1]` (255 bits for `Curve25519`, 256 bits for `secp256k1`). Binary circuits concatenate `a || b`. Every output is guaranteed canonically reduced to `[0, p - 1]` (including `ModNeg(0) = 0`).

## Constructions and Attribution

> **Scope and attribution note:** While prior elliptic-curve and MPC/ZK literature studies software/hardware and arithmetic-sharing implementations of `GF(2^255 - 19)` (Bernstein 2006) and `GF(2^256 - 2^32 - 977)` (SEC 2), standalone verified zero-NOT `{AND, XOR, XNOR}` Boolean circuit netlists covering both minimal-AND Karatsuba and ultra-low-`AD` carry-save Pareto profiles for these two prime fields have not been published as a unified benchmark suite. These circuits instantiate established binary arithmetic methods—recursive Karatsuba multiplication and squaring (1962), symmetric squaring, Wallace carry-save trees (1964), Sklansky parallel-prefix adders (1960), pseudo-Mersenne / Solinas sparse modular reduction (1999) keeping the intermediate 510/512-bit product in carry-save form `(r0, r1)` on `min_ad` profiles, and parallel speculative `(S_lo + tK, S_lo + tK + K)` final canonicalization—as concrete, machine-verified zero-NOT netlists.


## Formal SAT Equivalence Proofs (Kissat 4.0.4)

All six linear-arithmetic Pareto pairs (`min_and === min_ad`) are formally proven mathematically equivalent (`UNSAT` Tseitin CNF miters via Kissat 4.0.4):
- `c25519_add_min_and === c25519_add_min_ad` over all canonical `[0, p - 1]^2` (`12,063` vars, `40,763` clauses, `3.14s` `UNSAT`).
- `c25519_sub_min_and === c25519_sub_min_ad` over all $2^{510}$ bit patterns (`13,184` vars, `45,631` clauses, `4.91s` `UNSAT`).
- `c25519_neg_min_and === c25519_neg_min_ad` over all $2^{255}$ bit patterns (`6,585` vars, `22,539` clauses, `0.73s` `UNSAT`).
- `secp256k1_add_min_and === secp256k1_add_min_ad` over all canonical `[0, p - 1]^2` (`12,144` vars, `41,056` clauses, `3.99s` `UNSAT`).
- `secp256k1_sub_min_and === secp256k1_sub_min_ad` over all $2^{512}$ bit patterns (`13,221` vars, `45,745` clauses, `5.65s` `UNSAT`).
- `secp256k1_neg_min_and === secp256k1_neg_min_ad` over all $2^{256}$ bit patterns (`6,596` vars, `22,568` clauses, `0.51s` `UNSAT`).

## Verification

Run the standalone, zero-dependency verifier (15×15 boundary-value grids including `0, 1, p-1, p-2, 2^128-1, (p-1)^2` plus 256 random canonical field elements, exact stat/filename parity checks, and last-gate negative mutation controls on all 20 circuits):

```bash
python3 verify_ecc256.py
sha256sum -c SHA256SUMS
```

## References

- D. J. Bernstein, *Curve25519: New Diffie-Hellman Speed Records*, PKC 2006; RFC 7748; RFC 8032 (Ed25519).
- Certicom Research, *SEC 2: Recommended Elliptic Curve Domain Parameters* (`secp256k1`), Version 2.0, 2010.
- J. A. Solinas, *Generalized Mersenne Numbers*, Technical Report CORR 99-39, University of Waterloo, 1999.
- A. Karatsuba, Y. Ofman (1962); C. S. Wallace (1964); J. Sklansky (1960).

## License

MIT License — see [LICENSE](LICENSE).
