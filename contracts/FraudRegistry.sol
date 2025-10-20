// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title FraudRegistry
 * @notice Minimal registry to record AI-generated fraud alerts immutably.
 *         Stores reference IDs, model hash, score, threshold, and an inference hash.
 *         Emits events for easy indexing by off-chain services (TheGraph, etc.).
 *
 * SECURITY (for production):
 * - Add access control (Ownable/AccessControl) to restrict who can write.
 * - Consider EIP-712 typed data signatures for off-chain attestations.
 * - Avoid storing PII on-chain.
 */
contract FraudRegistry {
    struct Alert {
        address reporter;      // EOA or service that posted the alert
        string referenceId;    // off-chain transaction or case ID
        bytes32 modelHash;     // keccak256 hash of model artifact/version
        bytes32 inferenceHash; // keccak256 hash of inference input payload
        uint256 scoreBps;      // model score in basis points (e.g., 8456 = 0.8456)
        uint256 thresholdBps;  // threshold in basis points
        uint256 timestamp;     // block timestamp
        bool    isFraud;       // decision at time of recording
    }

    event FraudAlertRecorded(
        uint256 indexed alertId,
        address indexed reporter,
        string referenceId,
        bytes32 modelHash,
        bytes32 inferenceHash,
        uint256 scoreBps,
        uint256 thresholdBps,
        bool isFraud,
        uint256 timestamp
    );

    Alert[] public alerts;

    function recordAlert(
        string calldata referenceId,
        bytes32 modelHash,
        bytes32 inferenceHash,
        uint256 scoreBps,
        uint256 thresholdBps,
        bool isFraud
    ) external returns (uint256 alertId) {
        alerts.push(Alert({
            reporter: msg.sender,
            referenceId: referenceId,
            modelHash: modelHash,
            inferenceHash: inferenceHash,
            scoreBps: scoreBps,
            thresholdBps: thresholdBps,
            timestamp: block.timestamp,
            isFraud: isFraud
        }));
        alertId = alerts.length - 1;
        emit FraudAlertRecorded(alertId, msg.sender, referenceId, modelHash, inferenceHash, scoreBps, thresholdBps, isFraud, block.timestamp);
    }

    function getAlert(uint256 alertId) external view returns (Alert memory) {
        require(alertId < alerts.length, "invalid id");
        return alerts[alertId];
    }

    function totalAlerts() external view returns (uint256) {
        return alerts.length;
    }
}
