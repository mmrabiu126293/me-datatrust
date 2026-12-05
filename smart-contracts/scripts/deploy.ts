import { ethers, network } from "hardhat";
import * as fs from "fs";
import * as path from "path";

async function main() {
  const [deployer] = await ethers.getSigners();
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log("Network:", network.name);
  console.log("Deployer:", deployer.address);
  console.log("Balance:", ethers.formatEther(balance));
  if (balance === BigInt(0)) {
    throw new Error("Deployer has no funds on this network. Get test coins first.");
  }

  const factory = await ethers.getContractFactory("DataTrustRegistry");
  const contract = await factory.deploy();
  const tx = contract.deploymentTransaction();
  await contract.waitForDeployment();
  const receipt = tx ? await tx.wait() : null;

  const info = {
    network: network.name,
    chainId: Number((await ethers.provider.getNetwork()).chainId),
    rpcUrl: (network.config as any).url ?? "http://127.0.0.1:8545",
    address: await contract.getAddress(),
    txHash: tx ? tx.hash : null,
    blockNumber: receipt ? receipt.blockNumber : null,
    deployer: deployer.address,
    deployedAt: new Date().toISOString(),
  };

  const root = path.join(__dirname, "..", "..");
  fs.writeFileSync(path.join(root, "frontend", "deployment.json"), JSON.stringify(info, null, 2));
  fs.writeFileSync(path.join(root, "documentation", "deployment-" + network.name + ".json"), JSON.stringify(info, null, 2));
  console.log("Deployed:", info);
}

main().catch((e) => { console.error(e); process.exit(1); });
