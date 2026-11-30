import { ethers } from "hardhat";
import * as fs from "fs";

async function main() {
  if (fs.existsSync(".env") && fs.readFileSync(".env", "utf8").includes("DEPLOYER_PRIVATE_KEY")) {
    console.log("A key already exists in .env. Stopping so it is not overwritten.");
    return;
  }
  const w = ethers.Wallet.createRandom();
  fs.appendFileSync(".env", `DEPLOYER_PRIVATE_KEY=${w.privateKey}\n`);
  console.log("Test wallet address:", w.address);
}

main().catch((e) => { console.error(e); process.exit(1); });
