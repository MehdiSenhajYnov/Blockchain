import argparse

import requests as http_requests
from flask import Flask, jsonify, request

from Blockchain import Blockchain

app = Flask(__name__)
blockchain = Blockchain()
node_id = blockchain.node_id


@app.route('/mine', methods=['GET'])
def mine():
    last_proof = blockchain.last_block['proof']
    proof = blockchain.proof_of_work(last_proof)

    # Reward for mining (sender="0" means new coin)
    blockchain.new_transaction(sender="0", recipient=node_id, amount=10)

    block = blockchain.new_block(proof)

    return jsonify({
        'message': 'New Block Forged',
        'index': block['index'],
        'transactions': block['transactions'],
        'proof': block['proof'],
        'previous_hash': block['previous_hash'],
    }), 200


@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    values = request.get_json()

    try:
        index = blockchain.new_transaction(
            sender=values['sender'],
            recipient=values['recipient'],
            amount=values['amount'],
            signature=values.get('signature'),
            public_key=values.get('public_key'),
        )
    except (ValueError, KeyError) as e:
        return jsonify({'error': str(e)}), 400

    return jsonify({'message': f'Transaction will be added to Block {index}'}), 201


@app.route('/chain', methods=['GET'])
def full_chain():
    return jsonify({
        'chain': blockchain.chain,
        'length': len(blockchain.chain),
    }), 200


@app.route('/balance/<address>', methods=['GET'])
def get_balance(address):
    balance = blockchain.get_balance(address)
    return jsonify({
        'address': address,
        'balance': balance,
    }), 200


@app.route('/nodes/register', methods=['POST'])
def register_nodes():
    values = request.get_json()
    nodes = values.get('nodes')

    if not nodes:
        return jsonify({'error': 'Please supply a valid list of nodes'}), 400

    for node in nodes:
        blockchain.register_node(node)

    return jsonify({
        'message': 'New nodes have been added',
        'total_nodes': list(blockchain.nodes),
    }), 201


@app.route('/nodes/resolve', methods=['GET'])
def consensus():
    try:
        replaced = blockchain.resolve_conflicts()
    except http_requests.exceptions.ConnectionError:
        return jsonify({'message': 'Could not reach neighbour nodes'}), 503

    if replaced:
        response = {
            'message': 'Our chain was replaced',
            'new_chain': blockchain.chain,
        }
    else:
        response = {
            'message': 'Our chain is authoritative',
            'chain': blockchain.chain,
        }

    return jsonify(response), 200


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-p', '--port', default=5000, type=int, help='Port to listen on')
    args = parser.parse_args()

    app.run(host='0.0.0.0', port=args.port)
