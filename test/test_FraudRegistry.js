const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("FraudRegistry", function () {
  it("records and reads back an alert", async function () {
    const [sender] = await ethers.getSigners();
    const Factory = await ethers.getContractFactory("FraudRegistry");
    const contract = await Factory.deploy();
    await contract.waitForDeployment();

    const refId = "txn_abc";
    const modelHash = ethers.keccak256(ethers.toUtf8Bytes("model_v1"));
    const infHash = ethers.keccak256(ethers.toUtf8Bytes("inference_payload"));
    const scoreBps = 8123n;
    const thrBps = 7000n;
    const isFraud = true;

    const tx = await contract.recordAlert(refId, modelHash, infHash, scoreBps, thrBps, isFraud);
    await tx.wait();

    const count = await contract.totalAlerts();
    expect(count).to.equal(1);

    const alert = await contract.getAlert(0);
    expect(alert.reporter).to.equal(sender.address);
    expect(alert.referenceId).to.equal(refId);
    expect(alert.modelHash).to.equal(modelHash);
    expect(alert.inferenceHash).to.equal(infHash);
    expect(alert.scoreBps).to.equal(scoreBps);
    expect(alert.thresholdBps).to.equal(thrBps);
    expect(alert.isFraud).to.equal(isFraud);
  });
});
