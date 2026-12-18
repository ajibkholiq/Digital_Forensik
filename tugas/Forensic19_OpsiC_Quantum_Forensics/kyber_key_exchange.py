"""
Forensic19 - Pertemuan 19: Quantum Forensics (Opsi C: Implementasi Sederhana)
Implementasi Kyber / ML-KEM Key Exchange Sederhana menggunakan liboqs.

Fitur:
1. Memuat library native liboqs secara otomatis (mendukung folder lokal liboqs_bin).
2. Menjalankan simulasi pertukaran kunci (Key Encapsulation Mechanism / KEM) antara
   Alice (Penerima) dan Bob (Pengirim) untuk varian Kyber768 & standar NIST ML-KEM-512/768/1024.
3. Memverifikasi kesamaan shared secret (shared_secret_A == shared_secret_B).
4. Demonstrasi enkripsi & dekripsi bukti forensik digital dengan AES-256-GCM
   menggunakan shared secret hasil pertukaran kunci pasca-kuantum (mitigasi HNDL).
"""

import hashlib
import os
import sys
from pathlib import Path

# Arahkan OQS_INSTALL_PATH ke folder liboqs_bin lokal jika tersedia
BASE_DIR = Path(__file__).resolve().parent
LOCAL_OQS_DIR = BASE_DIR / "liboqs_bin"
if LOCAL_OQS_DIR.exists() and "OQS_INSTALL_PATH" not in os.environ:
    os.environ["OQS_INSTALL_PATH"] = str(LOCAL_OQS_DIR)

import oqs
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def run_kyber_key_exchange(algorithm: str) -> dict:
    """Melakukan simulasi lengkap KEM Key Exchange (Keygen -> Encaps -> Decaps)."""
    print("=" * 72)
    print(f"Simulasi Key Exchange: {algorithm}")
    print("=" * 72)

    # 1. Key Generation (Alice / Penerima)
    with oqs.KeyEncapsulation(algorithm) as alice:
        details = alice.details
        public_key = alice.generate_keypair()
        secret_key = alice.export_secret_key()

        print(f"[1] Alice membuat pasangan kunci {algorithm}:")
        print(f"    - Claimed NIST Security Level : Level {details['claimed_nist_level']}")
        print(f"    - IND-CCA Security            : {details['is_ind_cca']}")
        print(f"    - Ukuran Public Key           : {len(public_key)} bytes")
        print(f"    - Ukuran Secret Key           : {len(secret_key)} bytes")
        print(f"    - Preview Public Key (hex)    : {public_key[:24].hex()}...")

        # 2. Encapsulation (Bob / Pengirim menggunakan public_key Alice)
        with oqs.KeyEncapsulation(algorithm) as bob:
            ciphertext, shared_secret_bob = bob.encap_secret(public_key)
            print(f"\n[2] Bob melakukan enkapsulasi dengan Public Key Alice:")
            print(f"    - Ukuran Ciphertext           : {len(ciphertext)} bytes")
            print(f"    - Ukuran Shared Secret (Bob)  : {len(shared_secret_bob)} bytes")
            print(f"    - Shared Secret Bob (hex)     : {shared_secret_bob.hex()}")

        # 3. Decapsulation (Alice menggunakan secret_key untuk membuka ciphertext)
        shared_secret_alice = alice.decap_secret(ciphertext)
        print(f"\n[3] Alice melakukan dekapsulasi Ciphertext dengan Secret Key:")
        print(f"    - Ukuran Shared Secret (Alice): {len(shared_secret_alice)} bytes")
        print(f"    - Shared Secret Alice (hex)   : {shared_secret_alice.hex()}")

        # 4. Verifikasi kesesuaian Shared Secret
        assert shared_secret_alice == shared_secret_bob, "Shared secret tidak cocok!"
        print("\n[4] VERIFIKASI: shared_secret_alice == shared_secret_bob -> SUKSES (COCOK 100%)")

        return {
            "algorithm": algorithm,
            "nist_level": details["claimed_nist_level"],
            "public_key_bytes": len(public_key),
            "secret_key_bytes": len(secret_key),
            "ciphertext_bytes": len(ciphertext),
            "shared_secret_bytes": len(shared_secret_alice),
            "shared_secret": shared_secret_alice,
        }


def demo_forensic_evidence_encryption(shared_secret: bytes) -> None:
    """Demonstrasi enkripsi arsip manifest bukti digital menggunakan kunci pasca-kuantum."""
    print("\n" + "=" * 72)
    print("Demo Forensik: Proteksi Arsip Bukti Digital (ML-KEM-768 + AES-256-GCM)")
    print("=" * 72)

    evidence_manifest = (
        "CHAIN_OF_CUSTODY|CASE=DF-2026-019|"
        "EVIDENCE=disk_image_01.E01|"
        "SHA512=9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08|"
        "EXAMINER=Tim_Forensik_Digital|STATUS=SEALED_PQC"
    ).encode("utf-8")

    # Turunkan kunci 256-bit via SHA-256 (domain-separated)
    aes_key = hashlib.sha256(b"PQC-FORENSIC-EVIDENCE-V1:" + shared_secret).digest()
    nonce = os.urandom(12)
    aad = b"CASE-DF-2026-019"

    aesgcm = AESGCM(aes_key)
    encrypted_evidence = aesgcm.encrypt(nonce, evidence_manifest, aad)
    decrypted_evidence = aesgcm.decrypt(nonce, encrypted_evidence, aad)

    assert decrypted_evidence == evidence_manifest
    print(f"Plaintext Manifest  : {evidence_manifest.decode('utf-8')}")
    print(f"AES-256-GCM Key     : {aes_key.hex()}")
    print(f"Nonce (12 bytes)    : {nonce.hex()}")
    print(f"Ciphertext+Tag (hex): {encrypted_evidence[:32].hex()}... ({len(encrypted_evidence)} bytes)")
    print("Dekripsi & Autentikasi Integritas (GCM Tag): VALID (COCOK 100%)")


def main() -> None:
    print("========================================================================")
    print("  IMPLEMENTASI KYBER / ML-KEM KEY EXCHANGE DENGAN LIBOQS")
    print("========================================================================")
    print(f"Python Version        : {sys.version.split()[0]}")
    print(f"liboqs C Version      : {oqs.oqs_version()}")
    print(f"liboqs-python Version : {oqs.oqs_python_version()}")
    print(f"OQS_INSTALL_PATH      : {os.environ.get('OQS_INSTALL_PATH', '(system default)')}\n")

    # Jalankan demo untuk Kyber768 (draft Round 3, sesuai contoh slide) & NIST FIPS 203 ML-KEM
    algorithms = ["Kyber768", "ML-KEM-512", "ML-KEM-768", "ML-KEM-1024"]
    results = {}
    for alg in algorithms:
        results[alg] = run_kyber_key_exchange(alg)
        print()

    # Demonstrasi penggunaan shared secret ML-KEM-768 untuk mengamankan bukti forensik
    demo_forensic_evidence_encryption(results["ML-KEM-768"]["shared_secret"])


if __name__ == "__main__":
    main()
