import hashlib
import json

from ecdsa import SECP256k1, SigningKey, VerifyingKey, BadSignatureError


class Wallet:
    def __init__(self):
        self._signing_key = SigningKey.generate(curve=SECP256k1)
        self._verifying_key = self._signing_key.get_verifying_key()

    @property
    def private_key(self):
        return self._signing_key.to_string().hex()

    @property
    def public_key(self):
        return self._verifying_key.to_string().hex()

    @property
    def address(self):
        return self.get_address_from_public_key(self.public_key)

    def sign_transaction(self, sender, recipient, amount):
        """
        Sign a transaction with this wallet's private key.

        :param sender: Address of the sender
        :param recipient: Address of the recipient
        :param amount: Transaction amount
        :return: Signature as hex string
        """
        message = json.dumps({'sender': sender, 'recipient': recipient, 'amount': amount}, sort_keys=True).encode()
        signature = self._signing_key.sign(message)
        return signature.hex()

    @staticmethod
    def verify_signature(public_key_hex, signature_hex, sender, recipient, amount):
        """
        Verify a transaction signature.

        :param public_key_hex: Public key as hex string
        :param signature_hex: Signature as hex string
        :param sender: Address of the sender
        :param recipient: Address of the recipient
        :param amount: Transaction amount
        :return: True if valid, False otherwise
        """
        try:
            vk = VerifyingKey.from_string(bytes.fromhex(public_key_hex), curve=SECP256k1)
            message = json.dumps({'sender': sender, 'recipient': recipient, 'amount': amount}, sort_keys=True).encode()
            return vk.verify(bytes.fromhex(signature_hex), message)
        except BadSignatureError:
            return False

    @staticmethod
    def get_address_from_public_key(public_key_hex):
        """
        Derive an address from a public key (SHA-256 hash).

        :param public_key_hex: Public key as hex string
        :return: Address as hex string
        """
        return hashlib.sha256(public_key_hex.encode()).hexdigest()
