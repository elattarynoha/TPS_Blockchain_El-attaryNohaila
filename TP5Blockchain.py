
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

# Génération d'une paire de clés RSA 2048 bits
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=4096
)
public_key = private_key.public_key()

print("Clés RSA générées avec succès")


message = b"Blockchain et cryptographie asymetrique"

# Chiffrement
ciphertext = public_key.encrypt(
    message,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

# Déchiffrement
plaintext = private_key.decrypt(
    ciphertext,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

print("Message initial :", message)
print("Message déchiffré :", plaintext.decode())

#Création d’une signature

message = b"Transaction : Alice -> Bob : 3 BTC"
# Signature avec la clé privée
signature = private_key.sign(
    message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)
print("Signature (hex) :", signature.hex()[:80], "...")

# Vérification de la signature
try:
    public_key.verify(
        signature,
        message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    print("Signature valide — le message est authentique.")
except Exception:
    print("Signature invalide.")

# TAF : Modifie le message après signature
message_modifie = b"Transaction : Alice -> Bob : 30 BTC"  # 3 BTC modifié en 30 BTC


# Vérification de nouveau avec le message modifié
try:
    public_key.verify(
        signature,
        message_modifie,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    print("Signature valide — le message est authentique.")
except Exception:
    print("Signature invalide.")

def signer_message(privkey, msg: bytes) -> bytes:
   
    return privkey.sign(
        msg,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

def verifier_signature(pubkey, msg: bytes, sig: bytes) -> bool:
    """Retourne True si la signature est valide, False sinon."""
    try:
        pubkey.verify(
            sig,
            msg,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except:
        return False

# Test
msg = b"Test de signature"
sig = signer_message(private_key, msg)
print("Valide ?", verifier_signature(public_key, msg, sig))

#merkel root

import hashlib

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def hash_pair(left: str, right: str) -> str:
    return sha256_hex(bytes.fromhex(left) + bytes.fromhex(right))

def make_leaf_hashes(transactions):
    return [sha256_hex(tx.encode()) for tx in transactions]

def merkle_root(leaf_hashes):
    if not leaf_hashes:
        return ''
    current = leaf_hashes
    while len(current) > 1:
        if len(current) % 2 == 1:
            current.append(current[-1])
        current = [hash_pair(current[i], current[i+1]) for i in range(0, len(current), 2)]
    return current[0]

# Exemple
txs = ["Alice->Bob:5", "Bob->Charlie:3", "Dave->Eve:1"]
leaves = make_leaf_hashes(txs)
root = merkle_root(leaves)
print("Merkle Root :", root)
