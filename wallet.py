#!/usr/bin/env python3
"""
Bitcoin Wallet CLI
Author: Alexander Kulemin
No KYC. Pure Bitcoin. Works on Termux.
"""

import requests
import time
import json
from mnemonic import Mnemonic
from bitcoinlib.wallets import Wallet
from bitcoinlib.keys import Key

# ============================================================
# CONFIG
# ============================================================

BTC_NETWORK = 'bitcoin'

# ============================================================
# BTC FUNCTIONS
# ============================================================

def generate_seed():
    """Generate a 12-word seed phrase."""
    mnemo = Mnemonic("english")
    seed = mnemo.generate(strength=128)
    return seed

def seed_to_address(seed):
    """Generate BTC address from seed using bitcoinlib."""
    try:
        wallet = Wallet.create('temp_wallet', keys=seed, network='bitcoin')
        return wallet.address
    except Exception as e:
        return None

def get_btc_balance(address):
    """Get BTC balance from blockchain.info."""
    try:
        url = f"https://blockchain.info/q/addressbalance/{address}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return float(response.text) / 100000000
        return 0
    except:
        return 0

def get_btc_transactions(address):
    """Get recent BTC transactions."""
    try:
        url = f"https://blockchain.info/rawaddr/{address}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            txs = []
            for tx in data['txs'][:10]:
                amount = sum(out['value'] for out in tx['out']) / 1e8
                txs.append({
                    'hash': tx['hash'][:10],
                    'amount': amount,
                    'time': time.strftime('%Y-%m-%d %H:%M', time.gmtime(tx['time']))
                })
            return txs
        return []
    except:
        return []

# ============================================================
# CLI
# ============================================================

class BTCWallet:
    def __init__(self):
        self.seed = None
        self.address = None
        self.balance = 0

    def create_wallet(self):
        print("\n[+] Generating new wallet...")
        self.seed = generate_seed()
        self.address = seed_to_address(self.seed)
        
        print("\n✅ WALLET CREATED!")
        print(f"\n🔑 SEED PHRASE (SAVE THIS!):")
        print(f"{self.seed}")
        print(f"\n🟡 BTC Address: {self.address}")
        print(f"\n⚠️  Never share your seed phrase!")
        return True

    def import_wallet(self, seed):
        print("\n[+] Importing wallet...")
        self.seed = seed
        self.address = seed_to_address(seed)
        print(f"\n✅ WALLET IMPORTED!")
        print(f"🟡 BTC Address: {self.address}")
        return True

    def show_balance(self):
        if not self.address:
            print("❌ No wallet loaded.")
            return
        print("\n[+] Fetching balance...")
        self.balance = get_btc_balance(self.address)
        print(f"\n📊 BALANCE:")
        print(f"  🟡 BTC: {self.balance:.8f} BTC")

    def show_address(self):
        if not self.address:
            print("❌ No wallet loaded.")
            return
        print(f"\n🟡 BTC Address: {self.address}")

    def show_seed(self):
        if not self.seed:
            print("❌ No wallet loaded.")
            return
        print(f"\n🔑 SEED PHRASE: {self.seed}")

    def show_transactions(self):
        if not self.address:
            print("❌ No wallet loaded.")
            return
        print("\n📜 RECENT TRANSACTIONS:")
        txs = get_btc_transactions(self.address)
        if txs:
            for tx in txs:
                print(f"  {tx['time']} | {tx['amount']:.8f} BTC | {tx['hash']}...")
        else:
            print("  No recent transactions found.")

# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("      🔐 BTC WALLET CLI")
    print("      Author: Alexander Kulemin")
    print("      No KYC. Pure Bitcoin.")
    print("=" * 60)
    
    wallet = BTCWallet()
    
    while True:
        print("\n" + "-" * 40)
        print(" 1. Create new wallet")
        print(" 2. Import wallet (seed phrase)")
        print(" 3. Check balance")
        print(" 4. Show address")
        print(" 5. Show seed phrase")
        print(" 6. Show transactions")
        print(" 7. Exit")
        print("-" * 40)
        
        choice = input("\nChoice (1-7): ").strip()
        
        if choice == "1":
            wallet.create_wallet()
        elif choice == "2":
            seed = input("Enter seed phrase: ").strip()
            if seed:
                wallet.import_wallet(seed)
            else:
                print("❌ Seed cannot be empty.")
        elif choice == "3":
            wallet.show_balance()
        elif choice == "4":
            wallet.show_address()
        elif choice == "5":
            wallet.show_seed()
        elif choice == "6":
            wallet.show_transactions()
        elif choice == "7":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
