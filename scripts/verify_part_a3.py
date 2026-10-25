import hashlib
from pathlib import Path

def test_hashes():
    f1 = Path("config/phase7_plan_amendment_1.yaml")
    h1 = Path("config/phase7_plan_amendment_1.hash")
    f2 = Path("config/phase7_plan_amendment_2.yaml")
    h2 = Path("config/phase7_plan_amendment_2.hash")

    b1 = f1.read_bytes()
    b2 = f2.read_bytes()

    sha1_raw = hashlib.sha256(b1).hexdigest()
    sha2_raw = hashlib.sha256(b2).hexdigest()

    sha1_lf = hashlib.sha256(b1.replace(b"\r\n", b"\n")).hexdigest()
    sha2_lf = hashlib.sha256(b2.replace(b"\r\n", b"\n")).hexdigest()

    sha1_crlf = hashlib.sha256(b1.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()
    sha2_crlf = hashlib.sha256(b2.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()

    stored1 = h1.read_text().strip() if h1.exists() else "none"
    stored2 = h2.read_text().strip() if h2.exists() else "none"

    rec1 = "ca8071446c25662b6e42e4a1b2edbbf5a1afb6102dfe10df7db02397e5c0af35"
    rec2 = "21ad07c76615534b0200c2c94d681a51851508a8a47833075c742398d575c3ca"

    print("=== AMENDMENT 1 ===")
    print(f"Raw on disk SHA256: {sha1_raw}")
    print(f"LF normalized SHA:  {sha1_lf}")
    print(f"CRLF normalized SHA:{sha1_crlf}")
    print(f"Stored in .hash:    {stored1}")
    print(f"Recorded in prompt: {rec1}")
    print(f"Matches stored:     {sha1_raw == stored1 or sha1_lf == stored1}")
    print(f"Matches recorded:   {sha1_raw == rec1 or sha1_lf == rec1 or sha1_crlf == rec1}")

    print("\n=== AMENDMENT 2 ===")
    print(f"Raw on disk SHA256: {sha2_raw}")
    print(f"LF normalized SHA:  {sha2_lf}")
    print(f"CRLF normalized SHA:{sha2_crlf}")
    print(f"Stored in .hash:    {stored2}")
    print(f"Recorded in prompt: {rec2}")
    print(f"Matches stored:     {sha2_raw == stored2 or sha2_lf == stored2}")
    print(f"Matches recorded:   {sha2_raw == rec2 or sha2_lf == rec2 or sha2_crlf == rec2}")

if __name__ == "__main__":
    test_hashes()
