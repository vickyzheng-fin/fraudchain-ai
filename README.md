# Integration of Blockchain and AI for Transparent and Tamper-Proof Fraud Detection in Finance

A complete, **smart‑contract + AI** reference implementation:
- **Solidity** smart contract (`FraudRegistry.sol`) to **immutably record fraud alerts** with model metadata and signatures.
- **Python FastAPI AI service** that scores transactions and **publishes alerts on-chain** via **web3.py**.
- **Hardhat** dev tooling for contract compilation, local node, testing, and deployment.

> This repo is designed for research & demo purposes. Do **not** use as-is in production without security audits and key management hardening.

---

## Quickstart (Local)

### 0) Prereqs
- Node.js ≥ 18, Python ≥ 3.9
- `npm i -g pnpm` (optional) or use `npm`
- (Optional) Install **Foundry/Anvil** or rely on Hardhat's built-in network

### 1) Install & Compile Contracts
```bash
# In repo root
npm install
npx hardhat compile
```

### 2) Start a Local Chain
```bash
npx hardhat node
# Note the first private key + RPC URL from the console (defaults to http://127.0.0.1:8545)
```

### 3) Deploy the Contract
```bash
# In a new terminal
npx hardhat run scripts/deploy.js --network localhost
# Copy the printed contract address
```

### 4) Set Up Python Service
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configure env
cp .env.example .env
# Edit .env with your RPC URL, private key (use a local dev key), and contract address
```

### 5) Run the AI Service
```bash
uvicorn src.ai_service.app:app --reload --port 8000
```

### 6) Send a Sample Transaction to Classify & (if flagged) Log On-Chain
```bash
curl -X POST http://127.0.0.1:8000/predict_and_record -H "Content-Type: application/json" -d '{
  "amount": 899.0,
  "hour": 2,
  "is_international": 1,
  "merchant_cat": "luxury",
  "channel": "online",
  "region": "EU",
  "reference_id": "txn_12345"
}'
```
If predicted as fraud above the threshold, the service will **call the smart contract** and persist an immutable alert.

---

## Repository Structure
```
fraudchain-ai/
├── contracts/
│   └── FraudRegistry.sol
├── scripts/
│   └── deploy.js
├── test/
│   └── test_FraudRegistry.js
├── src/
│   └── ai_service/
│       ├── app.py
│       ├── model.py
│       └── web3_client.py
├── .env.example
├── package.json
├── hardhat.config.js
├── requirements.txt
├── README.md
└── LICENSE
```

## Security & Research Notes
- The contract stores **model hash** and **inference hash** so on-chain data can be matched to off-chain artifacts (model file, code version, inputs).
- The API **signs alert payloads** with the sender key used for the transaction; verifiable off-chain.
- Add **role-based access** and **event indexing** for production (see TODOs inside the contract).

## Citation
If you use this repository in academic work, please cite:
> *Integration of Blockchain and AI for Transparent and Tamper‑Proof Fraud Detection in Finance* (2025). GitHub repository.
