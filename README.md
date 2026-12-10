# ME DataTrust

Tamper-evident registry for datasets and their data-quality reports.
Built solo by Team Real Technologies for MetaEarth Hackathon 2026: HARBOR (track: AI & Trust Infrastructure).

## The problem

NGOs and researchers submit datasets and analysis reports, and later need to prove that neither was altered after submission.
A file hash alone proves the data is unchanged, but not the analysis. ME DataTrust registers two fingerprints:

- the SHA-256 of the dataset, and
- the SHA-256 of its quality report,

so the quality analysis is tamper-evident too.

## What it does

1. Choose a CSV or JSON file. Its SHA-256 is computed in your browser.
2. A local Python service runs a quality check: duplicate rows, missing values, and one anomaly check
   (Isolation Forest, confirmed by a robust median/MAD z-score so small files do not produce false alarms).
3. The report is written as canonical JSON (sorted keys, no spaces, no timestamps), and its SHA-256 is computed in the browser.
4. Register the dataset hash and the report hash under a dataset name in the `DataTrustRegistry` smart contract.
5. Verify later: choose a file and type its name. The page answers VERIFIED, MODIFIED, or NOT REGISTERED.
   Optionally choose the saved report.json to check the report as well.

## How it uses ME Network

The registry is a Solidity contract (`smart-contracts/contracts/DataTrustRegistry.sol`) deployed on the ME Hub testnet
(EVM chain ID 400, JSON-RPC `https://beta-hub-8545.explorer-testnet.me`).
Only hashes go on-chain. The data itself never leaves the user's computer.

### ME Network evidence

TODO (fill in after deployment):

- Contract address: TODO
- Deployment transaction: TODO
- Example registration transaction: TODO
- Final commit: TODO

## Repository layout

    smart-contracts/   Hardhat project: contract, 4 tests, deploy script
    backend/           quality_check.py (analysis) and server.py (local web server)
    frontend/          index.html (the page), contract-abi.json, vendor/ethers.umd.min.js
    sample-data/       sample.csv and its report
    documentation/     evidence and notes

## Run it locally (Windows, Git Bash)

Requirements: Node.js, Python 3, Chrome with the MetaMask extension.
Tested with Node 26, Python 3.14, Hardhat 2.29.

1. Install contract dependencies and run the tests (4 should pass):

        cd smart-contracts
        npm install
        npx hardhat test

2. Set up Python:

        cd backend
        python -m venv .venv
        source .venv/Scripts/activate
        pip install -r requirements.txt

3. Start a local test blockchain (leave this terminal running):

        cd smart-contracts
        npx hardhat node

4. In a second terminal, deploy the contract to it. This also writes `frontend/deployment.json`:

        cd smart-contracts
        npx hardhat run scripts/deploy.ts --network localhost

5. In a third terminal, start the page server:

        source backend/.venv/Scripts/activate
        python backend/server.py

6. Open http://localhost:8000 in Chrome.
7. In MetaMask, import Account #0 printed by `npx hardhat node`. It is a public test key that only works on the local chain.
   Never import a real key.
8. Click Connect wallet, choose `sample-data/sample.csv`, type a name, click Register, then Verify.

The local chain forgets everything when it is stopped. For persistent results use the ME testnet.

## Deploy to the ME testnet

1. Create a new test-only wallet. Put its private key in `smart-contracts/.env` as `DEPLOYER_PRIVATE_KEY=...`.
   `.env` is ignored by Git. Never commit a key.
2. Fund the wallet with test MEC from the official faucet.
3. Deploy:

        cd smart-contracts
        npx hardhat run scripts/deploy.ts --network meTestnet

   The first request to the RPC can be slow. If it times out, run the command again.
4. The script writes `frontend/deployment.json`, which points the page at the deployed contract and network.

## Notes on trust

- The report is deterministic for the same file and the same package versions (`backend/requirements.txt`).
  Anomaly detection can differ between library versions, so verification compares the saved report file
  you registered, not a regenerated one.
- The quality-check server only listens on 127.0.0.1.
- Dataset names are first come, first served. A name can be registered once.

## Scope

Deliberately not included: accounts, roles, organizations, API keys, a database, version history, an AI chat assistant, a dashboard.
