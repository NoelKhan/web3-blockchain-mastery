import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with:", deployer.address);
  console.log("Account balance:", (await ethers.provider.getBalance(deployer.address)).toString());

  // Deploy SimpleToken
  console.log("\n--- Deploying SimpleToken ---");
  const SimpleToken = await ethers.getContractFactory("SimpleToken");
  const token = await SimpleToken.deploy("My Token", "MTK", ethers.parseEther("1000000"));
  await token.waitForDeployment();
  console.log("SimpleToken deployed to:", await token.getAddress());

  // Deploy SimpleNFT
  console.log("\n--- Deploying SimpleNFT ---");
  const SimpleNFT = await ethers.getContractFactory("SimpleNFT");
  const nft = await SimpleNFT.deploy("My NFT", "MNFT", 10000, ethers.parseEther("0.01"));
  await nft.waitForDeployment();
  console.log("SimpleNFT deployed to:", await nft.getAddress());

  // Deploy MockERC20 for staking rewards
  console.log("\n--- Deploying Reward Token ---");
  const MockERC20 = await ethers.getContractFactory("MockERC20");
  const rewardToken = await MockERC20.deploy("Reward Token", "RWD", 18);
  await rewardToken.waitForDeployment();
  console.log("RewardToken deployed to:", await rewardToken.getAddress());

  // Deploy SimpleStaking
  console.log("\n--- Deploying SimpleStaking ---");
  const SimpleStaking = await ethers.getContractFactory("SimpleStaking");
  const staking = await SimpleStaking.deploy(
    await token.getAddress(),
    await rewardToken.getAddress(),
    ethers.parseEther("100") // 100 tokens per second
  );
  await staking.waitForDeployment();
  console.log("SimpleStaking deployed to:", await staking.getAddress());

  // Fund staking contract with rewards
  console.log("\n--- Funding Staking Contract ---");
  await rewardToken.mint(await staking.getAddress(), ethers.parseEther("1000000"));
  console.log("Funded staking contract with 1,000,000 reward tokens");

  // Summary
  console.log("\n=== DEPLOYMENT SUMMARY ===");
  console.log("SimpleToken:", await token.getAddress());
  console.log("SimpleNFT:", await nft.getAddress());
  console.log("RewardToken:", await rewardToken.getAddress());
  console.log("SimpleStaking:", await staking.getAddress());
  
  // Verification commands
  console.log("\n=== VERIFICATION COMMANDS ===");
  console.log(`npx hardhat verify --network ${process.env.NETWORK || "sepolia"} ${await token.getAddress()} "My Token" "MTK" "${ethers.parseEther("1000000")}"`);
  console.log(`npx hardhat verify --network ${process.env.NETWORK || "sepolia"} ${await nft.getAddress()} "My NFT" "MNFT" "10000" "${ethers.parseEther("0.01")}"`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
