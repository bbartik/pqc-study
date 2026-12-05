#!/usr/bin/env python3
"""Generate the per-module README / theory / worked-examples / exercises / references pages.

Hand-written parts (objectives, prerequisites, completion criteria, references) live in META below.
Mechanical parts (chapter summaries, lab lists, exercises) are extracted from the chapters and lab
docstrings, so they cannot drift from the code.  Run:  python3 tools/gen_modules.py
Only verified references are listed; add a reference only after checking it.
"""
import ast, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODS = ROOT / "modules"

REF = {
    "regev": "Oded Regev, *On lattices, learning with errors, random linear codes, and cryptography*, STOC 2005; J. ACM 56(6), 2009.",
    "lpr": "Vadim Lyubashevsky, Chris Peikert, Oded Regev, *On ideal lattices and learning with errors over rings*, EUROCRYPT 2010.",
    "ls": "Adeline Langlois, Damien Stehlé, *Worst-case to average-case reductions for module lattices*, Designs, Codes and Cryptography 75, 2015.",
    "ajtai": "Miklós Ajtai, *Generating hard instances of lattice problems*, STOC 1996.",
    "peikert": "Chris Peikert, *A Decade of Lattice Cryptography*, Foundations and Trends in Theoretical Computer Science 10(4), 2016.",
    "kyber": "Joppe Bos et al., *CRYSTALS-Kyber: a CCA-secure module-lattice-based KEM*, IEEE EuroS&P 2018.",
    "dilithium": "Léo Ducas et al., *CRYSTALS-Dilithium: a lattice-based digital signature scheme*, IACR TCHES 2018(1).",
    "fswa": "Vadim Lyubashevsky, *Fiat-Shamir with aborts: applications to lattice and factoring-based signatures*, ASIACRYPT 2009.",
    "shor": "Peter Shor, *Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer*, SIAM J. Computing 26(5), 1997.",
    "dh": "Whitfield Diffie, Martin Hellman, *New directions in cryptography*, IEEE Trans. Information Theory 22(6), 1976.",
    "rsa": "Ronald Rivest, Adi Shamir, Leonard Adleman, *A method for obtaining digital signatures and public-key cryptosystems*, CACM 21(2), 1978.",
    "lll": "Arjen Lenstra, Hendrik Lenstra, László Lovász, *Factoring polynomials with rational coefficients*, Mathematische Annalen 261, 1982.",
    "bkw": "Avrim Blum, Adam Kalai, Hal Wasserman, *Noise-tolerant learning, the parity problem, and the statistical query model*, J. ACM 50(4), 2003.",
    "cooley": "James Cooley, John Tukey, *An algorithm for the machine calculation of complex Fourier series*, Math. Computation 19(90), 1965.",
    "fo": "Eiichiro Fujisaki, Tatsuaki Okamoto, *Secure integration of asymmetric and symmetric encryption schemes*, CRYPTO 1999.",
    "kl": "Jonathan Katz, Yehuda Lindell, *Introduction to Modern Cryptography*, 3rd ed., CRC Press, 2020.",
    "hps": "Jeffrey Hoffstein, Jill Pipher, Joseph Silverman, *An Introduction to Mathematical Cryptography*, 2nd ed., Springer, 2014.",
    "f203": "NIST, FIPS 203, *Module-Lattice-Based Key-Encapsulation Mechanism Standard* (ML-KEM), 2024. https://csrc.nist.gov/pubs/fips/203/final",
    "f204": "NIST, FIPS 204, *Module-Lattice-Based Digital Signature Standard* (ML-DSA), 2024. https://csrc.nist.gov/pubs/fips/204/final",
    "f205": "NIST, FIPS 205, *Stateless Hash-Based Digital Signature Standard* (SLH-DSA), 2024. https://csrc.nist.gov/pubs/fips/205/final",
    "kyberslash": "Daniel J. Bernstein et al., *KyberSlash: Exploiting secret-dependent division timings in Kyber implementations*, IACR TCHES 2025 (ePrint 2024/1049). https://eprint.iacr.org/2024/1049",
    "rfc7748": "RFC 7748, *Elliptic Curves for Security* (X25519, X448).",
    "rfc8017": "RFC 8017, *PKCS #1: RSA Cryptography Specifications Version 2.2*.",
}

META = {
 "01-mathematical-foundations": dict(
    title="Module 1: Mathematical Foundations", status="Complete", hours="8 to 10 hours",
    why="Every later module computes with integers modulo q, vectors and matrices. This module builds exactly those tools, with numbers small enough to check by hand, including the primes, inverses and fast exponentiation that reappear in the NTT and in classical cryptography.",
    prereq=["Arithmetic and basic algebra", "Reading simple Python"],
    concepts=["Modular arithmetic and the clock picture", "Vectors, matrices, dot products", "Transpose and why orientation is a convention", "Linear systems and Gaussian elimination, with and without errors", "Primes, the extended Euclidean algorithm and modular inverses", "Square-and-multiply and Fermat's little theorem"],
    done=["You can reduce, add and multiply modulo a small q by hand and say what a residue class is.", "You can multiply a matrix by a vector and explain what each entry is.", "You can solve a small linear system mod p and explain why a few small errors break the method.", "You can compute 17 inverse modulo 3329 with the Euclidean steps and check it.", "You can say why exponentiation needs only about log2(e) multiplications.", "Labs 1 to 3 and 26 run and you can change their parameters and predict the result."],
    refs=["kl", "hps"]),
 "02-classical-cryptography": dict(
    title="Module 2: Classical Cryptography", status="Complete", hours="6 to 8 hours",
    why="Post-quantum cryptography replaces specific classical mechanisms. You need to know what Diffie-Hellman, RSA and elliptic curves do, what they assume, and why Shor's algorithm breaks them, to see what must be replaced and what need not be.",
    prereq=["Module 1 (modular arithmetic, modular inverses)"],
    concepts=["The key-exchange problem and Diffie-Hellman", "The discrete logarithm problem", "RSA and factoring", "Elliptic curves as another group with the same shape", "Forward secrecy and harvest now, decrypt later", "Period finding: what Shor's algorithm does and does not break"],
    done=["You can run a Diffie-Hellman exchange with p = 23 by hand and say what the eavesdropper must compute.", "You can generate a toy RSA key, encrypt and decrypt, and say why factoring n breaks it.", "You can add two points on a small elliptic curve and say how ECDH mirrors DH.", "You can turn a known order into a factor of N and say which step Shor's algorithm speeds up.", "You can say which primitives a quantum computer breaks and which it only weakens.", "Labs 19 to 22 run and their tests pass."],
    refs=["dh", "rsa", "shor", "kl", "hps"]),
 "03-learning-with-errors": dict(
    title="Module 3: Learning With Errors", status="Complete", hours="10 to 12 hours",
    why="LWE is the problem underneath ML-KEM and ML-DSA. The module builds a full working LWE encryption scheme with numbers small enough to follow, shows exactly where the noise helps and where it hurts, and explains why a small error turns an easy problem into a hard one, using LPN and a PAM4 signalling analogy.",
    prereq=["Module 1"],
    concepts=["The LWE problem and its decision and search forms", "Key generation, encryption, decryption", "Why decryption works: the algebra of cancellation", "Noise budget and decryption failure", "A deliberately weak instance that brute force can break", "LPN, the bit version, and why errors defeat elimination", "Noise margins: PAM2, PAM4 and the q/4 threshold"],
    done=["You can write down b = As + e and say which parts are public and which secret.", "You can derive the decryption residual and state the condition for correct decryption.", "You can explain why too little noise is insecure and too much noise breaks decryption.", "You can explain why elimination on noisy equations is right only with probability (1 - tau)^n.", "You can compare the noise margins of PAM2 and PAM4 and relate LWE decryption to a PAM2 decision.", "Labs 4 to 8 and 27 run, and you can force and explain a decryption failure."],
    refs=["regev", "peikert", "bkw", "kl"]),
 "04-computer-representation-and-arithmetic": dict(
    title="Module 4: Computer Representation and Arithmetic", status="Complete", hours="5 to 6 hours",
    why="Cryptographic code is arithmetic on fixed-width machine integers. Overflow, signed versus unsigned, and packing decide whether an implementation is correct and constant-time. Mathematically correct code can still be wrong on a computer.",
    prereq=["Modules 1, 3 and 6", "NumPy (pip install -r requirements.txt)"],
    concepts=["Fixed-width integers, two's complement and overflow", "Choosing a width from a bound", "NumPy dtypes and silent overflow", "RSA big-integer limbs versus LWE small coefficients", "Barrett and Montgomery reduction", "Bit packing (ByteEncode12) and rejecting malformed input"],
    done=["You can say what wrap_signed(200, 8) is and why.", "You can compute the bit width needed for a 256-term sum of coefficients below q = 3329.", "You can show an int16 or int32 polynomial product going wrong and fix it by choosing the dtype from a bound.", "You can explain why 256 coefficients pack into 384 bytes and where 1184 bytes for an ML-KEM-768 public key comes from.", "Labs 16 to 18 run and their tests pass."],
    refs=["kl", "f203"]),
 "05-lattice-foundations": dict(
    title="Module 5: Lattice Foundations", status="Complete", hours="5 to 6 hours",
    why="Lattices are the geometry behind LWE and SIS. Seeing a lattice, and why a good basis makes problems easy while a bad basis hides them, explains what the security assumption really says.",
    prereq=["Module 1"], concepts=["Lattices and bases", "Unimodular changes of basis", "Shortest and closest vector problems (SVP, CVP)", "Good and bad bases, the Hadamard ratio", "Babai rounding and Gauss reduction", "Why LWE is a lattice problem"],
    done=["You can describe a lattice as integer combinations of basis vectors.", "You can state SVP and CVP and say which is hard in high dimension.", "You can build a bad basis of a lattice from a good one and explain why it is the same lattice.", "You can show Babai rounding succeed on a good basis and fail on a bad one.", "Lab 28 runs and its tests pass."], refs=["ajtai", "peikert", "lll", "hps"]),
 "06-polynomial-arithmetic": dict(
    title="Module 6: Polynomial Arithmetic", status="Complete", hours="5 to 6 hours",
    why="ML-KEM and ML-DSA do not compute with integer vectors but with polynomials modulo x^256 + 1. This module builds that arithmetic from scratch.",
    prereq=["Modules 1 and 3"],
    concepts=["Adding and multiplying polynomials", "Polynomial rings and reduction modulo x^n + 1", "Negacyclic wraparound: x^n = -1", "Schoolbook multiplication and its O(n^2) cost"],
    done=["You can multiply two small polynomials and reduce modulo x^4 + 1 by hand.", "You can explain why x^n = -1 makes the reduction a sign flip.", "Lab 9 runs and you can count the multiplications it uses."],
    refs=["lpr", "kyber"]),
 "07-ring-lwe": dict(
    title="Module 7: Ring-LWE", status="Complete", hours="4 to 5 hours",
    why="Ring-LWE puts the LWE equations over a polynomial ring, shrinking keys and speeding up multiplication. Module-LWE, used by ML-KEM and ML-DSA, sits between plain LWE and Ring-LWE.",
    prereq=["Modules 3 and 6"], concepts=["Standard, Ring and Module LWE side by side", "A ring element as a negacyclic matrix", "A working Ring-LWE scheme", "Why structure shrinks keys", "The cost of structure (assumptions about ideal lattices)"],
    done=["You can compare the three variants by key size and structure.", "You can write the negacyclic matrix of a small polynomial and say why its entries wrap with a minus sign.", "You can encrypt and decrypt with the toy Ring-LWE scheme and say where the noise comes from.", "Lab 29 runs and its tests pass."], refs=["lpr", "peikert"]),
 "08-module-lwe": dict(
    title="Module 8: Module-LWE", status="Complete (toy scheme); expansion planned", hours="3 hours",
    why="Module-LWE is the exact structure of ML-KEM and ML-DSA. This module builds a small encryption scheme with it, using column vectors as FIPS 203 does.",
    prereq=["Modules 3, 6 and 7"], concepts=["Vectors and matrices of polynomials", "Module rank k", "Two extra noise terms in the ciphertext", "Encoding a whole byte in one ciphertext"],
    done=["You can write the Module-LWE equations u = A^T r + e1 and v = b^T r + e2 + m'.", "You can explain the residual noise e^T r + e2 - s^T e1.", "Lab 10 runs and you can predict how sizes change with k."],
    refs=["ls", "kyber"]),
 "09-number-theoretic-transform": dict(
    title="Module 9: Number Theoretic Transform", status="Complete", hours="5 to 6 hours",
    why="The NTT turns the O(n^2) polynomial multiplication of Module 6 into O(n log n), and is the reason ML-KEM and ML-DSA are fast. This module explains why it works and builds one from scratch.",
    prereq=["Modules 1 and 6"], concepts=["Evaluation, pointwise multiplication and interpolation", "Roots of unity mod q", "The negacyclic transform and the twist", "Which primes allow a complete transform", "The ML-KEM incomplete NTT (zeta = 17)"],
    done=["You can explain evaluation, pointwise multiplication and interpolation as a multiplication method.", "You can find a primitive 2n-th root of unity mod q and say when none exists.", "You can say why ML-KEM's NTT stops one layer early.", "Lab 30 runs, matches schoolbook multiplication, and its tests pass."], refs=["cooley", "f203"]),
 "10-ml-kem": dict(
    title="Module 10: ML-KEM", status="Complete", hours="8 to 10 hours",
    why="This module assembles everything into FIPS 203: parameters, compression, SHA-3, the Fujisaki-Okamoto transform and implicit rejection, with a from-scratch implementation checked against an independent one.",
    prereq=["Modules 3, 6, 8 and 9"],
    concepts=["Parameter sets ML-KEM-512, 768, 1024", "Noise and ciphertext compression", "SHA-3 and SHAKE as building blocks", "The Fujisaki-Okamoto transform and implicit rejection", "Mapping tutorial notation to FIPS 203"],
    done=["You can state q = 3329, n = 256 and the three (k, eta1, eta2, du, dv) sets.", "You can explain why implicit rejection returns a pseudorandom key instead of an error.", "Lab 11 runs and Lab 12 agrees with an independent implementation."],
    refs=["f203", "kyber", "fo", "regev"]),
 "11-post-quantum-digital-signatures": dict(
    title="Module 11: Post-Quantum Digital Signatures", status="Complete", hours="10 to 12 hours",
    why="Signatures use different hard problems and a different design (Fiat-Shamir with aborts, hash trees, NTRU lattices). This module covers SIS, ML-DSA, SLH-DSA, FN-DSA and the code-based KEM HQC, then ties them into one map.",
    prereq=["Modules 3, 6 and 10 (recommended)"],
    concepts=["SIS and Ajtai's hash", "Fiat-Shamir with aborts and rejection sampling", "ML-DSA (FIPS 204)", "SLH-DSA (FIPS 205)", "FN-DSA (draft FIPS 206)", "HQC (code-based KEM)"],
    done=["You can explain why rejection sampling makes a signature independent of the secret.", "You can derive an ML-DSA public key and signature size from its parameters.", "You can explain how WOTS+, Merkle trees and FORS combine in SLH-DSA.", "Labs 13 to 15 run."],
    refs=["ajtai", "fswa", "dilithium", "f204", "f205", "lll"]),
 "12-pqc-protocol-integration": dict(
    title="Module 12: PQC Protocol Integration", status="Complete", hours="6 to 8 hours",
    why="Algorithms only matter inside protocols. This module shows how hybrid key exchange is wired into TLS 1.3, IKEv2 and SSH, and keeps a map of the relevant RFCs.",
    prereq=["Module 10 (KEM interface)"],
    concepts=["The hybrid X25519MLKEM768 group in TLS 1.3", "IKEv2 and SSH integration", "Key derivation, forward secrecy, authentication versus key establishment", "RFC and standards map"],
    done=["You can explain why hybrids concatenate shared secrets and feed them into one KDF.", "You can say what changes on the wire (message sizes) when a hybrid group is used.", "You can name the RFC or draft for each protocol integration and its status."],
    refs=["f203"]),
 "13-cryptographic-security-and-implementation": dict(
    title="Module 13: Cryptographic Security and Implementation", status="Complete", hours="8 to 10 hours",
    why="A correct algorithm can still be broken by its implementation. This module covers attacks on the lattice problem (lattice reduction), timing side channels, randomness failures, known-answer tests against NIST vectors, and what validation does and does not mean.",
    prereq=["Module 5 (lattices)", "Module 10 (ML-KEM)"],
    concepts=["Lattice reduction (LLL) and why noise defeats it", "Timing side channels and constant-time code", "Randomness: where it is consumed and what repeats break", "Known-answer tests and NIST ACVP vectors", "Key checks and implicit rejection as input validation", "CAVP, CMVP and what validation covers"],
    done=["You can explain why LLL breaks the toy LWE instance and why enough noise defeats it.", "You can recover a secret from a naive comparison's step count and fix the leak.", "You can say which random inputs ML-KEM and ML-DSA consume and what a repeat does.", "You can run the NIST ML-KEM vectors against the lab 11 code and explain the modified-ciphertext cases.", "You can say what passing known-answer tests does not prove.", "Labs 23 to 25 run and their tests pass."],
    refs=["lll", "kyberslash", "f203", "f204", "peikert"]),
}


def chapter_summary(path):
    text = path.read_text()
    title = re.match(r"# (.*)\n", text).group(1)
    for para in re.split(r"\n\s*\n", text.split("\n", 1)[1]):
        p = para.strip()
        if p and not p.startswith(("#", "```", "|", "-", "*", ">", "<", "$$")):
            return title, " ".join(p.split())[:320]
    return title, ""


def lab_info(path):
    doc = ast.get_docstring(ast.parse(path.read_text())) or ""
    first = doc.splitlines()[0]
    ex = ""
    m = re.search(r"(?ms)^Exercises\n(.*?)(?:\n\S|\Z)", doc)
    if m:
        ex = m.group(1).rstrip()
    return first, ex


def book_of(stem):
    import importlib.util
    return None


def main():
    # book URL for each chapter, to link into the topic books
    spec = re.search(r"BOOK_FILES = (\{.*?\n\})", (ROOT / "build_site.py").read_text(), re.S)
    books = eval(spec.group(1))
    url = {stem: f"/{b}/{stem}.html" for b, stems in books.items() for stem in stems}
    def link(d, stem):
        return url.get(stem, f"/modules/{d}/ch-{stem}.html")
    names = sorted(META)
    for i, d in enumerate(names):
        m, out = META[d], MODS / d
        out.mkdir(exist_ok=True)
        chs = sorted((out / "chapters").glob("*.md")) if (out / "chapters").exists() else []
        labs = sorted((out / "labs").glob("lab[0-9][0-9]_*.py")) if (out / "labs").exists() else []
        planned = m["status"] == "Planned"
        prev = f"[{META[names[i-1]]['title']}](/modules/{names[i-1]}/)" if i else "Start of the curriculum"
        nxt = f"[{META[names[i+1]]['title']}](/modules/{names[i+1]}/)" if i + 1 < len(names) else "End of the curriculum"
        L = [f"# {m['title']}", "", f"**Status:** {m['status']}  ", f"**Estimated study time:** {m['hours']}", "",
             "## Why this module", "", m["why"], "", "## Prerequisites", ""] + [f"- {p}" for p in m["prereq"]]
        L += ["", "## Concepts", ""] + [f"- {c}" for c in m["concepts"]]
        L += ["", "## Reading order", ""]
        if chs:
            for k, c in enumerate(chs, 1):
                t, _ = chapter_summary(c)
                L.append(f"{k}. [{t}]({link(d, c.stem)})")
            L.append("")
            L.append("Then read [Theory](theory.html) for the summary, work through [Worked examples](worked-examples.html), do the [Exercises](exercises.html), and check [References](references.html).")
        else:
            L.append("Not yet written. See [PROGRESS.md](https://github.com/bbartik/pqc-study/blob/main/PROGRESS.md) for the plan." if planned else "See the Theory page.")
        L += ["", "## Labs", ""]
        if labs:
            L.append("Each lab is educational and **not for production**. Run from the repository root:")
            L.append("")
            L.append("```")
            L.append(f"cd modules/{d}/labs")
            for lb in labs:
                L.append(f"python3 {lb.name}")
            L.append("```")
            L.append("")
            for lb in labs:
                L.append(f"- [{lab_info(lb)[0].rstrip('.')}](/labs/{lb.stem.replace('_', '-')}.html)")
            L.append("")
            L.append(f"Tests: `python3 -m pytest modules/{d}/tests`. Every lab prints fixed output (fixed seeds) that the tests compare against its docstring.")
        else:
            L.append("No labs yet." if planned else "No standalone labs in this module; see the labs in neighbouring modules and the exercises.")
        L += ["", "## Completion criteria", ""] + [f"- [ ] {c}" for c in m["done"]]
        L += ["", "## Navigation", "", f"Previous: {prev}  ", f"Next: {nxt}  ", "[All modules](/modules/)", ""]
        (out / "README.md").write_text("\n".join(L))
        if planned:
            continue
        # theory
        T = [f"# Theory: {m['title'].split(':')[1].strip()}", "",
             "The chapters, in order, with their opening idea. Intuition comes first in each chapter, notation second.", ""]
        for c in chs:
            t, s = chapter_summary(c)
            T += [f"## [{t}]({link(d, c.stem)})", "", s, ""]
        if not chs:
            T += ["This module's theory is covered in the neighbouring modules' chapters and in the labs' docstrings.", ""]
        (out / "theory.md").write_text("\n".join(T))
        # worked examples
        W = [f"# Worked examples: {m['title'].split(':')[1].strip()}", "",
             "Small numbers, every intermediate step shown. The worked examples live in the chapters and in the labs, whose output you can reproduce.", ""]
        for c in chs:
            t, _ = chapter_summary(c)
            W.append(f"- Chapter: [{t}]({link(d, c.stem)})")
        for lb in labs:
            W.append(f"- Lab: [{lab_info(lb)[0].rstrip('.')}](/labs/{lb.stem.replace('_', '-')}.html), with its expected output")
        W.append("")
        (out / "worked-examples.md").write_text("\n".join(W))
        # exercises
        E = [f"# Exercises: {m['title'].split(':')[1].strip()}", "",
             "Taken from the lab docstrings, so each exercise names the lab and code you change. Attempt each before reading the chapters' answers.", ""]
        n = 0
        for lb in labs:
            first, ex = lab_info(lb)
            if ex:
                E += [f"## {first.rstrip('.')}", "", textwrap_ex(ex), ""]
                n += 1
        if not n:
            E += ["No lab exercises in this module yet.", ""]
        (out / "exercises.md").write_text("\n".join(E))
        # references
        R = [f"# References: {m['title'].split(':')[1].strip()}", "",
             "Only sources that have been checked are listed. Standards link to NIST or the RFC Editor.", ""]
        R += [f"- {REF[k]}" for k in m["refs"]]
        R.append("")
        (out / "references.md").write_text("\n".join(R))


def textwrap_ex(ex):
    import textwrap
    return textwrap.dedent(ex)


if __name__ == "__main__":
    main()
