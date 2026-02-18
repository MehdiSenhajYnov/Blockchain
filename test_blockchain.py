import json

from Blockchain import Blockchain
from Wallet import Wallet

# Créer une nouvelle blockchain
bc = Blockchain()

print("=" * 60)
print("   BLOCKCHAIN - Démo complète avec Wallets & Signatures")
print("=" * 60)

# 1. Affichage du node_id
print(f"\n1. Node ID : {bc.node_id}")

# 2. Enregistrement de noeuds
print("\n2. Enregistrement de noeuds...")
bc.register_node("http://192.168.0.1:5000")
bc.register_node("http://192.168.0.2:5000")
print(f"   Noeuds enregistrés : {bc.nodes}")

# 3. Création de wallets
print("\n3. Création des wallets...")
alice = Wallet()
bob = Wallet()
mineur = Wallet()
print(f"   Alice  : {alice.address[:16]}...")
print(f"   Bob    : {bob.address[:16]}...")
print(f"   Mineur : {mineur.address[:16]}...")

# 4. Minage initial → récompense au mineur
print("\n4. Minage du bloc #2 (récompense au mineur)...")
last_proof = bc.last_block['proof']
proof = bc.proof_of_work(last_proof)
bc.new_transaction(sender="0", recipient=mineur.address, amount=10)
block = bc.new_block(proof)
print(f"   Bloc #{block['index']} miné ! Proof = {proof}")
print(f"   Solde du mineur : {bc.get_balance(mineur.address)}")

# 5. Mineur envoie des coins à Alice (signé)
print("\n5. Mineur envoie 4 coins à Alice...")
sig = mineur.sign_transaction(mineur.address, alice.address, 4)
bc.new_transaction(
    sender=mineur.address,
    recipient=alice.address,
    amount=4,
    signature=sig,
    public_key=mineur.public_key,
)
print("   Transaction signée et ajoutée avec succès !")

# 6. Alice envoie des coins à Bob (signé)
print("\n6. Alice envoie 2 coins à Bob...")
sig = alice.sign_transaction(alice.address, bob.address, 2)
bc.new_transaction(
    sender=alice.address,
    recipient=bob.address,
    amount=2,
    signature=sig,
    public_key=alice.public_key,
)
print("   Transaction signée et ajoutée avec succès !")

# 7. Minage pour confirmer les transactions
print("\n7. Minage du bloc #3 pour confirmer les transactions...")
last_proof = bc.last_block['proof']
proof = bc.proof_of_work(last_proof)
bc.new_transaction(sender="0", recipient=mineur.address, amount=10)
block = bc.new_block(proof)
print(f"   Bloc #{block['index']} miné ! Proof = {proof}")

# 8. Affichage des soldes
print("\n8. Soldes actuels :")
print(f"   Mineur : {bc.get_balance(mineur.address)}")
print(f"   Alice  : {bc.get_balance(alice.address)}")
print(f"   Bob    : {bc.get_balance(bob.address)}")

# 9. Test erreur : solde insuffisant
print("\n9. Test : Alice essaie d'envoyer 100 coins (solde insuffisant)...")
try:
    sig = alice.sign_transaction(alice.address, bob.address, 100)
    bc.new_transaction(
        sender=alice.address,
        recipient=bob.address,
        amount=100,
        signature=sig,
        public_key=alice.public_key,
    )
except ValueError as e:
    print(f"   ERREUR ATTENDUE : {e}")

# 10. Test erreur : signature invalide (Bob signe au nom d'Alice)
print("\n10. Test : Bob signe une transaction au nom d'Alice...")
try:
    sig = bob.sign_transaction(alice.address, bob.address, 1)
    bc.new_transaction(
        sender=alice.address,
        recipient=bob.address,
        amount=1,
        signature=sig,
        public_key=bob.public_key,
    )
except ValueError as e:
    print(f"   ERREUR ATTENDUE : {e}")

# 11. Affichage de la chaîne complète
print("\n11. Chaîne complète :")
print(json.dumps(bc.chain, indent=4, default=str))

# 12. Validation de la chaîne
print("\n12. Validation de la chaîne...")
is_valid = bc.valid_chain(bc.chain)
print(f"   La chaîne est valide : {is_valid}")

print("\n" + "=" * 60)
print("   Démo terminée !")
print("=" * 60)
