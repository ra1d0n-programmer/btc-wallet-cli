#!/usr/bin/env python3
"""
Bitcoin Wallet CLI
Author: Alexander Kulemin
No KYC. Pure Bitcoin.
"""

import requests
import time
import hashlib
from mnemonic import Mnemonic
from bitcoinlib.wallets import Wallet

def generate_seed():
    mnemo = Mnemonic("english")
    return mnemo.generate(strength=128)

def seed_to_address(seed):
    try:
        wallet = Wallet.create('temp_wallet', keys=seed, network='bitcoin', witness_type='legacy')
        return wallet.address
    except:
        try:
            from bitcoinlib.keys import Key
            from mnemonic import Mnemonic
            mnemo = Mnemonic("english")
            seed_bytes = mnemo.to_seed(seed)
            key = Key(seed=seed_bytes.hex())
            return key.address()
        except:
            return None

def get_balance(address):
    try:
        r = requests.get(f"https://blockchain.info/q/addressbalance/{address}", timeout=10)
        return float(r.text) / 1e8 if r.status_code == 200 else 0
    except:
        return 0

def get_txs(address):
    try:
        r = requests.get(f"https://blockchain.info/rawaddr/{address}", timeout=10)
        if r.status_code != 200:
            return []
        data = r.json()
        txs = []
        for tx in data['txs'][:10]:
            amount = sum(out['value'] for out in tx['out']) / 1e8
            txs.append({'hash': tx['hash'][:10], 'amount': amount, 'time': time.strftime('%Y-%m-%d %H:%M', time.gmtime(tx['time']))})
        return txs
    except:
        return []

class BTCWallet:
    def __init__(self):
        self.seed = None
        self.address = None

    def create_wallet(self):
        print("\n[+] Generating...")
        self.seed = generate_seed()
        self.address = seed_to_address(self.seed)
        print("\n✅ WALLET CREATED!")
        print(f"\n🔑 SEED: {self.seed}")
        print(f"\n🟡 BTC Address: {self.address}")
        if self.address is None:
            print("\n[!] Address generation failed. Retrying with bitcoinlib fallback...")
            try:
                wallet = Wallet.create('temp_wallet2', keys=self.seed, network='bitcoin', witness_type='legacy')
                self.address = wallet.address
                print(f"🟡 BTC Address: {self.address}")
            except:
                print("[!] Still failed. Check bitcoinlib installation.")
        return True

    def import_wallet(self, seed):
        self.seed = seed
        self.address = seed_to_address(seed)
        if self.address is None:
            try:
                wallet = Wallet.create('temp_wallet2', keys=seed, network='bitcoin', witness_type='legacy')
                self.address = wallet.address
            except:
                pass
        print(f"\n✅ IMPORTED!\n🟡 Address: {self.address}")

    def show_balance(self):
        if not self.address:
            print("❌ No wallet.")
            return
        bal = get_balance(self.address)
        print(f"\n📊 BALANCE: {bal:.8f} BTC")

    def show_address(self):
        if not self.address:
            print("❌ No wallet.")
            return
        print(f"\n🟡 Address: {self.address}")

    def show_seed(self):
        if not self.seed:
            print("❌ No wallet.")
            return
        print(f"\n🔑 SEED: {self.seed}")

    def show_txs(self):
        if not self.address:
            print("❌ No wallet.")
            return
        txs = get_txs(self.address)
        if txs:
            for tx in txs:
                print(f"  {tx['time']} | {tx['amount']:.8f} BTC | {tx['hash']}...")
        else:
            print("  No transactions.")

def main():
    print("="*60)
    print("      🔐 BTC WALLET CLI")
    print("      Author: Alexander Kulemin")
    print("      No KYC. Pure Bitcoin.")
    print("="*60)
    wallet = BTCWallet()
    while True:
        print("\n" + "-"*40)
        print(" 1. Create wallet")
        print(" 2. Import wallet")
        print(" 3. Balance")
        print(" 4. Address")
        print(" 5. Seed")
        print(" 6. Transactions")
        print(" 7. Exit")
        print("-"*40)
        choice = input("Choice: ").strip()
        if choice == "1":
            wallet.create_wallet()
        elif choice == "2":
            seed = input("Seed: ").strip()
            if seed:
                wallet.import_wallet(seed)
        elif choice == "3":
            wallet.show_balance()
        elif choice == "4":
            wallet.show_address()
        elif choice == "5":
            wallet.show_seed()
        elif choice == "6":
            wallet.show_txs()
        elif choice == "7":
            print("👋 Bye!")
            break
        else:
            print("❌ Invalid.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Bye!")
