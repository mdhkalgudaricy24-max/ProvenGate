"""Sign or verify a package with a key that never leaves Azure Key Vault.
Usage: python gate.py sign|verify app.zip app.sig
"""
import hashlib
import os
import sys

from azure.identity import AzureCliCredential
from azure.keyvault.keys import KeyClient
from azure.keyvault.keys.crypto import CryptographyClient, SignatureAlgorithm

action, package, sig_file = sys.argv[1:4]
cred = AzureCliCredential(process_timeout=60)
vault_url = f"https://{os.environ['VAULT']}.vault.azure.net"
key = KeyClient(vault_url, cred).get_key("provengate-key")
crypto = CryptographyClient(key, cred)

with open(package, "rb") as f:
    digest = hashlib.sha256(f.read()).digest()

if action == "sign":
    with open(sig_file, "wb") as f:
        f.write(crypto.sign(SignatureAlgorithm.rs256, digest).signature)
    print("SIGNED")
elif action == "verify":
    with open(sig_file, "rb") as f:
        ok = crypto.verify(SignatureAlgorithm.rs256, digest, f.read()).is_valid
    print("ALLOWED: signature is valid" if ok else "BLOCKED: signature does not match")
    sys.exit(0 if ok else 1)
else:
    sys.exit("first argument must be sign or verify")

