import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";

dotenv.config();

const key = process.env.DEPLOYER_PRIVATE_KEY;

const config: HardhatUserConfig = {
  solidity: "0.8.28",
  networks: {
    meTestnet: {
      url: "https://beta-hub-8545.explorer-testnet.me",
      chainId: 400,
      accounts: key ? [key] : [],
    },
  },
};

export default config;
