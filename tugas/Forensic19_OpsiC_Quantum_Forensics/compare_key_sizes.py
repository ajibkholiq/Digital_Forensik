"""
Forensic19 - Pertemuan 19: Quantum Forensics (Opsi C: Implementasi Sederhana)
Perbandingan Ukuran Kunci & Performa:
- Post-Quantum (liboqs): Kyber768, ML-KEM-512, ML-KEM-768, ML-KEM-1024
- Klasik (OpenSSL/cryptography): RSA-2048, ECC-256 (SECP256R1 / P-256), ECC-256 (X25519)

Menghasilkan:
- perbandingan_ukuran_key.csv
- hasil_benchmark.json
- grafik_perbandingan_ukuran_key.png
- grafik_perbandingan_kecepatan.png
"""

import csv
import json
import os
import statistics
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOCAL_OQS_DIR = BASE_DIR / "liboqs_bin"
if LOCAL_OQS_DIR.exists() and "OQS_INSTALL_PATH" not in os.environ:
    os.environ["OQS_INSTALL_PATH"] = str(LOCAL_OQS_DIR)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import oqs
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa, x25519


def benchmark_ml_kem(alg: str, label: str, iterations: int = 200) -> dict:
    keygen_times = []
    encap_times = []
    decap_times = []

    pub_len = sec_len = ct_len = ss_len = 0
    nist_level = 0

    for _ in range(iterations):
        with oqs.KeyEncapsulation(alg) as alice, oqs.KeyEncapsulation(alg) as bob:
            t0 = time.perf_counter()
            pk = alice.generate_keypair()
            t1 = time.perf_counter()
            sk = alice.export_secret_key()

            t2 = time.perf_counter()
            ct, ss_bob = bob.encap_secret(pk)
            t3 = time.perf_counter()

            t4 = time.perf_counter()
            ss_alice = alice.decap_secret(ct)
            t5 = time.perf_counter()

            assert ss_alice == ss_bob
            keygen_times.append((t1 - t0) * 1000)
            encap_times.append((t3 - t2) * 1000)
            decap_times.append((t5 - t4) * 1000)

            pub_len = len(pk)
            sec_len = len(sk)
            ct_len = len(ct)
            ss_len = len(ss_alice)
            nist_level = alice.details["claimed_nist_level"]

    return {
        "algoritma": label,
        "oqs_name": alg,
        "kategori": "Post-Quantum (Lattice / Module-LWE)",
        "tahan_kuantum": "Ya (Aman terhadap Shor & Grover)",
        "nist_level": f"NIST Level {nist_level}",
        "public_key_raw_bytes": pub_len,
        "private_key_raw_bytes": sec_len,
        "public_key_der_bytes": pub_len,
        "private_key_der_bytes": sec_len,
        "ciphertext_or_exchange_bytes": ct_len,
        "shared_secret_bytes": ss_len,
        "total_wire_bytes": pub_len + ct_len,
        "keygen_ms": round(statistics.mean(keygen_times), 4),
        "encap_or_agree_ms": round(statistics.mean(encap_times), 4),
        "decap_or_decrypt_ms": round(statistics.mean(decap_times), 4),
        "total_exchange_ms": round(
            statistics.mean(keygen_times)
            + statistics.mean(encap_times)
            + statistics.mean(decap_times),
            4,
        ),
    }


def benchmark_rsa_2048(iterations: int = 20) -> dict:
    keygen_times = []
    enc_times = []
    dec_times = []

    pub_der_len = priv_der_len = ct_len = 0
    raw_modulus_bytes = 2048 // 8  # 256 bytes

    sample_secret = os.urandom(32)

    for _ in range(iterations):
        t0 = time.perf_counter()
        priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        t1 = time.perf_counter()
        pub = priv.public_key()

        t2 = time.perf_counter()
        ct = pub.encrypt(
            sample_secret,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        t3 = time.perf_counter()

        t4 = time.perf_counter()
        pt = priv.decrypt(
            ct,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        t5 = time.perf_counter()
        assert pt == sample_secret

        keygen_times.append((t1 - t0) * 1000)
        enc_times.append((t3 - t2) * 1000)
        dec_times.append((t5 - t4) * 1000)

        pub_der = pub.public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        priv_der = priv.private_bytes(
            serialization.Encoding.DER,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        pub_der_len = len(pub_der)
        priv_der_len = len(priv_der)
        ct_len = len(ct)

    return {
        "algoritma": "RSA-2048 (OAEP-SHA256)",
        "oqs_name": "RSA-2048",
        "kategori": "Klasik (Integer Factorization)",
        "tahan_kuantum": "Tidak (Rentan Shor's Algorithm)",
        "nist_level": "Klasik ~112-bit",
        "public_key_raw_bytes": raw_modulus_bytes,
        "private_key_raw_bytes": raw_modulus_bytes,
        "public_key_der_bytes": pub_der_len,
        "private_key_der_bytes": priv_der_len,
        "ciphertext_or_exchange_bytes": ct_len,
        "shared_secret_bytes": 32,
        "total_wire_bytes": pub_der_len + ct_len,
        "keygen_ms": round(statistics.mean(keygen_times), 4),
        "encap_or_agree_ms": round(statistics.mean(enc_times), 4),
        "decap_or_decrypt_ms": round(statistics.mean(dec_times), 4),
        "total_exchange_ms": round(
            statistics.mean(keygen_times)
            + statistics.mean(enc_times)
            + statistics.mean(dec_times),
            4,
        ),
    }


def benchmark_ecc_p256(iterations: int = 200) -> dict:
    keygen_times = []
    agree_bob_times = []
    agree_alice_times = []

    pub_raw_len = priv_raw_len = pub_der_len = priv_der_len = ss_len = 0

    for _ in range(iterations):
        t0 = time.perf_counter()
        alice_priv = ec.generate_private_key(ec.SECP256R1())
        t1 = time.perf_counter()
        alice_pub = alice_priv.public_key()

        t2 = time.perf_counter()
        bob_priv = ec.generate_private_key(ec.SECP256R1())
        bob_pub = bob_priv.public_key()
        ss_bob = bob_priv.exchange(ec.ECDH(), alice_pub)
        t3 = time.perf_counter()

        t4 = time.perf_counter()
        ss_alice = alice_priv.exchange(ec.ECDH(), bob_pub)
        t5 = time.perf_counter()

        assert ss_alice == ss_bob
        keygen_times.append((t1 - t0) * 1000)
        agree_bob_times.append((t3 - t2) * 1000)
        agree_alice_times.append((t5 - t4) * 1000)

        pub_raw = alice_pub.public_bytes(
            serialization.Encoding.X962,
            serialization.PublicFormat.UncompressedPoint,
        )
        pub_der = alice_pub.public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        priv_der = alice_priv.private_bytes(
            serialization.Encoding.DER,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        pub_raw_len = len(pub_raw)  # 65 bytes uncompressed (33 bytes compressed)
        priv_raw_len = 32  # 256-bit scalar
        pub_der_len = len(pub_der)
        priv_der_len = len(priv_der)
        ss_len = len(ss_alice)

    return {
        "algoritma": "ECC-256 (ECDH P-256)",
        "oqs_name": "SECP256R1",
        "kategori": "Klasik (Elliptic Curve DLP)",
        "tahan_kuantum": "Tidak (Rentan Shor's Algorithm)",
        "nist_level": "Klasik 128-bit",
        "public_key_raw_bytes": pub_raw_len,
        "private_key_raw_bytes": priv_raw_len,
        "public_key_der_bytes": pub_der_len,
        "private_key_der_bytes": priv_der_len,
        "ciphertext_or_exchange_bytes": pub_raw_len,
        "shared_secret_bytes": ss_len,
        "total_wire_bytes": pub_raw_len * 2,
        "keygen_ms": round(statistics.mean(keygen_times), 4),
        "encap_or_agree_ms": round(statistics.mean(agree_bob_times), 4),
        "decap_or_decrypt_ms": round(statistics.mean(agree_alice_times), 4),
        "total_exchange_ms": round(
            statistics.mean(keygen_times)
            + statistics.mean(agree_bob_times)
            + statistics.mean(agree_alice_times),
            4,
        ),
    }


def benchmark_x25519(iterations: int = 200) -> dict:
    keygen_times = []
    agree_bob_times = []
    agree_alice_times = []

    pub_raw_len = priv_raw_len = pub_der_len = priv_der_len = ss_len = 0

    for _ in range(iterations):
        t0 = time.perf_counter()
        alice_priv = x25519.X25519PrivateKey.generate()
        t1 = time.perf_counter()
        alice_pub = alice_priv.public_key()

        t2 = time.perf_counter()
        bob_priv = x25519.X25519PrivateKey.generate()
        bob_pub = bob_priv.public_key()
        ss_bob = bob_priv.exchange(alice_pub)
        t3 = time.perf_counter()

        t4 = time.perf_counter()
        ss_alice = alice_priv.exchange(bob_pub)
        t5 = time.perf_counter()

        assert ss_alice == ss_bob
        keygen_times.append((t1 - t0) * 1000)
        agree_bob_times.append((t3 - t2) * 1000)
        agree_alice_times.append((t5 - t4) * 1000)

        pub_raw = alice_pub.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        priv_raw = alice_priv.private_bytes(
            serialization.Encoding.Raw,
            serialization.PrivateFormat.Raw,
            serialization.NoEncryption(),
        )
        pub_der = alice_pub.public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        priv_der = alice_priv.private_bytes(
            serialization.Encoding.DER,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        pub_raw_len = len(pub_raw)
        priv_raw_len = len(priv_raw)
        pub_der_len = len(pub_der)
        priv_der_len = len(priv_der)
        ss_len = len(ss_alice)

    return {
        "algoritma": "ECC-256 (X25519)",
        "oqs_name": "X25519",
        "kategori": "Klasik (Montgomery Curve ECDLP)",
        "tahan_kuantum": "Tidak (Rentan Shor's Algorithm)",
        "nist_level": "Klasik ~128-bit",
        "public_key_raw_bytes": pub_raw_len,
        "private_key_raw_bytes": priv_raw_len,
        "public_key_der_bytes": pub_der_len,
        "private_key_der_bytes": priv_der_len,
        "ciphertext_or_exchange_bytes": pub_raw_len,
        "shared_secret_bytes": ss_len,
        "total_wire_bytes": pub_raw_len * 2,
        "keygen_ms": round(statistics.mean(keygen_times), 4),
        "encap_or_agree_ms": round(statistics.mean(agree_bob_times), 4),
        "decap_or_decrypt_ms": round(statistics.mean(agree_alice_times), 4),
        "total_exchange_ms": round(
            statistics.mean(keygen_times)
            + statistics.mean(agree_bob_times)
            + statistics.mean(agree_alice_times),
            4,
        ),
    }


def generate_charts(rows: list[dict]) -> None:
    # Filter baris unik utama untuk grafik (ML-KEM-512, ML-KEM-768, ML-KEM-1024, RSA-2048, ECC P-256, X25519)
    chart_rows = [r for r in rows if r["oqs_name"] != "Kyber768"]
    labels = [
        "ML-KEM-512\n(Kyber-512)",
        "ML-KEM-768\n(Kyber-768)",
        "ML-KEM-1024\n(Kyber-1024)",
        "RSA-2048\n(DER/OAEP)",
        "ECC-256\n(P-256)",
        "ECC-256\n(X25519)",
    ]

    pub_sizes = [r["public_key_der_bytes"] for r in chart_rows]
    priv_sizes = [r["private_key_der_bytes"] for r in chart_rows]
    ct_sizes = [r["ciphertext_or_exchange_bytes"] for r in chart_rows]

    # Grafik 1: Perbandingan Ukuran Kunci & Ciphertext (Bytes)
    x = np.arange(len(labels))
    width = 0.25

    fig, ax = plt.subplots(figsize=(11, 6), dpi=180)
    b1 = ax.bar(x - width, pub_sizes, width, label="Public Key (bytes)", color="#1f4e79")
    b2 = ax.bar(x, priv_sizes, width, label="Private/Secret Key (bytes)", color="#c0392b")
    b3 = ax.bar(x + width, ct_sizes, width, label="Ciphertext / Exchange Payload (bytes)", color="#2e8b57")

    ax.set_ylabel("Ukuran (Bytes)", fontsize=11, fontweight="bold")
    ax.set_title(
        "Perbandingan Ukuran Kunci & Ciphertext: Kyber (ML-KEM) vs RSA-2048 vs ECC-256",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.legend(frameon=True, fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(0, max(priv_sizes) * 1.18)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{int(h)}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.8,
                fontweight="bold",
            )

    plt.tight_layout()
    plt.savefig(BASE_DIR / "grafik_perbandingan_ukuran_key.png")
    plt.close()

    # Grafik 2: Perbandingan Kecepatan Total Key Exchange (ms - skala logaritmik)
    totals = [r["total_exchange_ms"] for r in chart_rows]
    colors = ["#1f77b4", "#1f4e79", "#0d2f4f", "#d62728", "#2ca02c", "#17becf"]

    fig, ax = plt.subplots(figsize=(10.5, 5.5), dpi=180)
    bars = ax.bar(labels, totals, color=colors, width=0.55)
    ax.set_yscale("log")
    ax.set_ylabel("Rata-rata Waktu Total Key Exchange (ms, skala log)", fontsize=10.5, fontweight="bold")
    ax.set_title(
        "Perbandingan Waktu Total Key Exchange (Keygen + Encaps/Encrypt + Decaps/Decrypt)",
        fontsize=12,
        fontweight="bold",
        pad=14,
    )
    ax.grid(axis="y", which="both", linestyle="--", alpha=0.4)
    ax.set_ylim(min(totals) * 0.4, max(totals) * 3.0)

    for bar in bars:
        h = bar.get_height()
        ax.annotate(
            f"{h:.3f} ms",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(BASE_DIR / "grafik_perbandingan_kecepatan.png")
    plt.close()


def main() -> None:
    print("=" * 95)
    print("  BENCHMARK & PERBANDINGAN UKURAN KUNCI: KYBER (ML-KEM) vs RSA-2048 vs ECC-256")
    print("=" * 95)
    print(f"liboqs version: {oqs.oqs_version()} | liboqs-python version: {oqs.oqs_python_version()}\n")

    results = [
        benchmark_ml_kem("ML-KEM-512", "ML-KEM-512 (Kyber512)", iterations=200),
        benchmark_ml_kem("ML-KEM-768", "ML-KEM-768 (Kyber768)", iterations=200),
        benchmark_ml_kem("Kyber768", "Kyber768 (Draft Round 3)", iterations=200),
        benchmark_ml_kem("ML-KEM-1024", "ML-KEM-1024 (Kyber1024)", iterations=200),
        benchmark_rsa_2048(iterations=20),
        benchmark_ecc_p256(iterations=200),
        benchmark_x25519(iterations=200),
    ]

    # Simpan JSON
    with open(BASE_DIR / "hasil_benchmark.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "liboqs_version": oqs.oqs_version(),
                "liboqs_python_version": oqs.oqs_python_version(),
                "results": results,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    # Simpan CSV
    fieldnames = list(results[0].keys())
    with open(BASE_DIR / "perbandingan_ukuran_key.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Cetak tabel ringkas ke terminal
    header = (
        f"{'Algoritma':<26} | {'PubKey(B)':>9} | {'PrivKey(B)':>10} | "
        f"{'CT/Exch(B)':>10} | {'Wire(B)':>7} | {'Total(ms)':>9}"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r['algoritma']:<26} | {r['public_key_der_bytes']:>9} | "
            f"{r['private_key_der_bytes']:>10} | {r['ciphertext_or_exchange_bytes']:>10} | "
            f"{r['total_wire_bytes']:>7} | {r['total_exchange_ms']:>9.4f}"
        )

    # Hitung rasio terhadap RSA-2048 & ECC-256
    ml768 = next(r for r in results if r["oqs_name"] == "ML-KEM-768")
    ml1024 = next(r for r in results if r["oqs_name"] == "ML-KEM-1024")
    rsa2048 = next(r for r in results if r["oqs_name"] == "RSA-2048")
    p256 = next(r for r in results if r["oqs_name"] == "SECP256R1")
    x255 = next(r for r in results if r["oqs_name"] == "X25519")

    print("\nAnalisis Rasio Ukuran Public Key:")
    print(
        f"  - ML-KEM-768 ({ml768['public_key_der_bytes']} B) vs RSA-2048 DER ({rsa2048['public_key_der_bytes']} B): "
        f"{ml768['public_key_der_bytes'] / rsa2048['public_key_der_bytes']:.2f}x lebih besar"
    )
    print(
        f"  - ML-KEM-768 ({ml768['public_key_der_bytes']} B) vs ECC P-256 Raw ({p256['public_key_raw_bytes']} B): "
        f"{ml768['public_key_der_bytes'] / p256['public_key_raw_bytes']:.2f}x lebih besar"
    )
    print(
        f"  - ML-KEM-768 ({ml768['public_key_der_bytes']} B) vs X25519 Raw ({x255['public_key_raw_bytes']} B): "
        f"{ml768['public_key_der_bytes'] / x255['public_key_raw_bytes']:.2f}x lebih besar"
    )
    print(
        f"  - ML-KEM-1024 ({ml1024['public_key_der_bytes']} B) vs X25519 Raw ({x255['public_key_raw_bytes']} B): "
        f"{ml1024['public_key_der_bytes'] / x255['public_key_raw_bytes']:.2f}x lebih besar "
        f"(sesuai referensi slide 20: Kyber 1568 bytes vs ECC 32 bytes)"
    )

    print("\nAnalisis Kecepatan Total Key Exchange:")
    print(
        f"  - ML-KEM-768 ({ml768['total_exchange_ms']:.4f} ms) vs RSA-2048 ({rsa2048['total_exchange_ms']:.4f} ms): "
        f"{rsa2048['total_exchange_ms'] / ml768['total_exchange_ms']:.1f}x lebih cepat dari RSA-2048!"
    )

    generate_charts(results)
    print("\nFile output tersimpan:")
    print("  - hasil_benchmark.json")
    print("  - perbandingan_ukuran_key.csv")
    print("  - grafik_perbandingan_ukuran_key.png")
    print("  - grafik_perbandingan_kecepatan.png")


if __name__ == "__main__":
    main()
