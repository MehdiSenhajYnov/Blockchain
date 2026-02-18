"""
Tests des endpoints de l'API REST Flask (app.py).
Lancer d'abord le serveur : python app.py
Puis exécuter : python test_api.py
"""

import requests

BASE_URL = "http://localhost:5000"


def sep(title):
    print(f"\n{'=' * 60}")
    print(f"   {title}")
    print("=" * 60)


# 1. Chaîne initiale
sep("1. GET /chain — Chaîne initiale")
r = requests.get(f"{BASE_URL}/chain")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Longueur : {data['length']}")
print(f"   Blocs : {len(data['chain'])}")

# 2. Minage d'un premier bloc
sep("2. GET /mine — Minage du bloc #2")
r = requests.get(f"{BASE_URL}/mine")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Bloc #{data['index']} miné, proof = {data['proof']}")
print(f"   Transactions : {len(data['transactions'])}")

# 3. Minage d'un second bloc
sep("3. GET /mine — Minage du bloc #3")
r = requests.get(f"{BASE_URL}/mine")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Bloc #{data['index']} miné, proof = {data['proof']}")

# 4. Transaction simple (sender="0", pas de signature requise)
sep("4. POST /transactions/new — Transaction de récompense")
r = requests.post(f"{BASE_URL}/transactions/new", json={
    "sender": "0",
    "recipient": "test-address-123",
    "amount": 5,
})
print(f"   Status : {r.status_code}")
print(f"   Réponse : {r.json()['message']}")

# 5. Transaction invalide (sender != "0" sans signature)
sep("5. POST /transactions/new — Transaction sans signature (erreur attendue)")
r = requests.post(f"{BASE_URL}/transactions/new", json={
    "sender": "fake-sender",
    "recipient": "fake-recipient",
    "amount": 1,
})
print(f"   Status : {r.status_code}")
print(f"   Erreur : {r.json()['error']}")

# 6. Transaction avec champs manquants
sep("6. POST /transactions/new — Champs manquants (erreur attendue)")
r = requests.post(f"{BASE_URL}/transactions/new", json={
    "sender": "only-sender",
})
print(f"   Status : {r.status_code}")
print(f"   Erreur : {r.json()['error']}")

# 7. Vérifier le solde
sep("7. GET /balance — Solde d'une adresse")
r = requests.get(f"{BASE_URL}/balance/test-address-123")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Adresse : {data['address']}")
print(f"   Solde : {data['balance']}")

# 8. Minage pour confirmer la transaction du step 4
sep("8. GET /mine — Minage pour confirmer les transactions")
r = requests.get(f"{BASE_URL}/mine")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Bloc #{data['index']} miné")
print(f"   Transactions dans le bloc : {len(data['transactions'])}")

# 9. Revérifier le solde (maintenant confirmé)
sep("9. GET /balance — Solde après confirmation")
r = requests.get(f"{BASE_URL}/balance/test-address-123")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Solde : {data['balance']}")

# 10. Enregistrement de noeuds
sep("10. POST /nodes/register — Enregistrement de noeuds")
r = requests.post(f"{BASE_URL}/nodes/register", json={
    "nodes": ["http://localhost:5001", "http://localhost:5002"],
})
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Message : {data['message']}")
print(f"   Noeuds : {data['total_nodes']}")

# 11. Enregistrement sans noeuds (erreur attendue)
sep("11. POST /nodes/register — Liste vide (erreur attendue)")
r = requests.post(f"{BASE_URL}/nodes/register", json={
    "nodes": [],
})
print(f"   Status : {r.status_code}")
print(f"   Erreur : {r.json()['error']}")

# 12. Consensus (resolve — les noeuds 5001/5002 ne tournent pas)
sep("12. GET /nodes/resolve — Consensus")
r = requests.get(f"{BASE_URL}/nodes/resolve")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Message : {data['message']}")
if r.status_code == 503:
    print("   (Normal : les noeuds voisins ne sont pas en ligne)")

# 13. Chaîne finale
sep("13. GET /chain — Chaîne finale")
r = requests.get(f"{BASE_URL}/chain")
data = r.json()
print(f"   Status : {r.status_code}")
print(f"   Longueur finale : {data['length']}")

print(f"\n{'=' * 60}")
print("   Tous les tests API terminés !")
print("=" * 60)
