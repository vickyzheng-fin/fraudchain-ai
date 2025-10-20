const hre = require("hardhat");

async function main() {
  const FraudRegistry = await hre.ethers.getContractFactory("FraudRegistry");
  const fraudRegistry = await FraudRegistry.deploy();
  await fraudRegistry.waitForDeployment();
  const address = await fraudRegistry.getAddress();
  console.log("FraudRegistry deployed to:", address);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
