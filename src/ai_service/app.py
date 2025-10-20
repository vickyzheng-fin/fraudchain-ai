from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import hashlib, json
import pandas as pd
from .model import train_model, CATS
from .web3_client import get_chain
from web3 import Web3

app = FastAPI(title="FraudChain AI Service")

# train once on startup (demo)
MODEL = train_model(seed=0)

class Txn(BaseModel):
    amount: float = Field(..., ge=0)
    hour: int = Field(..., ge=0, le=23)
    is_international: int = Field(..., ge=0, le=1)
    merchant_cat: str
    channel: str
    region: str
    reference_id: str

def model_hash() -> bytes:
    # simple version hash
    return Web3.keccak(text=MODEL.version)

def inference_hash(payload: dict) -> bytes:
    s = json.dumps(payload, sort_keys=True)
    return Web3.keccak(text=s)

@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL.version}

@app.post("/predict")
def predict(txn: Txn):
    df = pd.DataFrame([txn.dict()]).drop(columns=["reference_id"])
    proba = MODEL.predict_proba(df)
    return {"proba": proba, "threshold": MODEL.threshold, "isFraud": proba >= MODEL.threshold}

@app.post("/predict_and_record")
def predict_and_record(txn: Txn):
    # Validate cats
    if txn.merchant_cat not in CATS["merchant_cat"] or txn.channel not in CATS["channel"] or txn.region not in CATS["region"]:
        raise HTTPException(status_code=400, detail="Invalid categorical value")
    payload = txn.dict()
    df = pd.DataFrame([payload]).drop(columns=["reference_id"])
    proba = MODEL.predict_proba(df)
    is_fraud = proba >= MODEL.threshold

    # If fraud, write on-chain
    if is_fraud:
        try:
            w3, acct, contract, cfg = get_chain()
            tx = contract.functions.recordAlert(
                payload["reference_id"],
                model_hash(),
                inference_hash(payload),
                int(round(proba * 10000)),   # score in basis points
                int(round(MODEL.threshold * 10000)),
                True
            ).build_transaction({
                "from": acct.address,
                "nonce": w3.eth.get_transaction_count(acct.address),
                "gas": 500000,
                "maxFeePerGas": w3.to_wei("2", "gwei"),
                "maxPriorityFeePerGas": w3.to_wei("1", "gwei"),
                "chainId": cfg.chain_id
            })
            signed = acct.sign_transaction(tx)
            tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            return {"proba": proba, "threshold": MODEL.threshold, "isFraud": True, "txHash": receipt.transactionHash.hex()}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"On-chain record failed: {e}")
    else:
        return {"proba": proba, "threshold": MODEL.threshold, "isFraud": False, "txHash": None}
