import os
import json
from dataclasses import dataclass
from eth_account import Account
from eth_account.signers.local import LocalAccount
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

@dataclass
class ChainConfig:
    rpc_url: str
    private_key: str
    contract_address: str
    chain_id: int = 31337

ABI = [
  {
    "inputs":[
      {"internalType":"string","name":"referenceId","type":"string"},
      {"internalType":"bytes32","name":"modelHash","type":"bytes32"},
      {"internalType":"bytes32","name":"inferenceHash","type":"bytes32"},
      {"internalType":"uint256","name":"scoreBps","type":"uint256"},
      {"internalType":"uint256","name":"thresholdBps","type":"uint256"},
      {"internalType":"bool","name":"isFraud","type":"bool"}
    ],
    "name":"recordAlert",
    "outputs":[{"internalType":"uint256","name":"alertId","type":"uint256"}],
    "stateMutability":"nonpayable",
    "type":"function"
  }
]

def get_chain() -> tuple[Web3, LocalAccount, any]:
    cfg = ChainConfig(
        rpc_url=os.getenv("RPC_URL", "http://127.0.0.1:8545"),
        private_key=os.getenv("PRIVATE_KEY", ""),
        contract_address=os.getenv("CONTRACT_ADDRESS", ""),
        chain_id=int(os.getenv("CHAIN_ID", "31337"))
    )
    if not cfg.private_key or not cfg.contract_address:
        raise RuntimeError("Missing PRIVATE_KEY or CONTRACT_ADDRESS in env")
    w3 = Web3(Web3.HTTPProvider(cfg.rpc_url))
    acct: LocalAccount = Account.from_key(cfg.private_key)
    contract = w3.eth.contract(address=Web3.to_checksum_address(cfg.contract_address), abi=ABI)
    return w3, acct, contract, cfg
