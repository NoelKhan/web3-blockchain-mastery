import { ethers } from "hardhat";
import { ContractTransactionResponse } from "ethers";

interface InteractionResult {
  success: boolean;
  txHash?: string;
  error?: string;
}

async function interact(name: string, fn: () => Promise<ContractTransactionResponse>): Promise<InteractionResult> {
  try {
    console.log(`\n--- ${name} ---`);
    const tx = await fn();
    const receipt = await tx.wait();
    console.log(`✓ Success! Tx: ${receipt?.hash}`);
    return { success: true, txHash: receipt?.hash };
  } catch (error: any) {
    console.log(`✗ Failed: ${error.message}`);
    return { success: false, error: error.message };
  }
}

async function main() {
  // Get contract addresses from environment or use defaults
  const TOKEN_ADDRESS = process.env.TOKEN_ADDRESS || "";
  const NFT_ADDRESS = process.env.NFT_ADDRESS || "";
  const STAKING_ADDRESS = process.env.STAKING_ADDRESS || "";

  if (!TOKEN_ADDRESS || !NFT_ADDRESS || !STAKING_ADDRESS) {
    console.log("Please set TOKEN_ADDRESS, NFT_ADDRESS, and STAKING_ADDRESS environment variables");
    console.log("\nExample:");
    console.log('TOKEN_ADDRESS=0x... NFT_ADDRESS=0x... STAKING_ADDRESS=0x... npx hardhat run scripts/interact.ts --network sepolia');
    return;
  }

  const [user] = await ethers.getSigners();
  console.log("Interacting as:", user.address);

  // Connect to contracts
  const token = await ethers.getContractAt("SimpleToken", TOKEN_ADDRESS);
  const nft = await ethers.getContractAt("SimpleNFT", NFT_ADDRESS);
  const staking = await ethers.getContractAt("SimpleStaking", STAKING_ADDRESS);

  // Token interactions
  console.log("\n========== TOKEN INTERACTIONS ==========");
  
  const balance = await token.balanceOf(user.address);
  console.log(`Current balance: ${ethers.formatEther(balance)} tokens`);

  await interact("Transfer 100 tokens to self", () =>
    token.transfer(user.address, ethers.parseEther("100"))
  );

  await interact("Approve staking contract", () =>
    token.approve(STAKING_ADDRESS, ethers.MaxUint256)
  );

  // Staking interactions
  console.log("\n========== STAKING INTERACTIONS ==========");

  const stakedBalance = await staking.stakedBalance(user.address);
  console.log(`Currently staked: ${ethers.formatEther(stakedBalance)} tokens`);

  if (stakedBalance === 0n) {
    await interact("Stake 100 tokens", () =>
      staking.stake(ethers.parseEther("100"))
    );
  }

  const earned = await staking.earned(user.address);
  console.log(`Earned rewards: ${ethers.formatEther(earned)} tokens`);

  if (earned > 0n) {
    await interact("Claim rewards", () =>
      staking.claimRewards()
    );
  }

  // NFT interactions
  console.log("\n========== NFT INTERACTIONS ==========");

  const nftBalance = await nft.balanceOf(user.address);
  console.log(`NFTs owned: ${nftBalance}`);

  const publicMintEnabled = await nft.publicMintEnabled();
  console.log(`Public mint enabled: ${publicMintEnabled}`);

  if (publicMintEnabled) {
    const mintPrice = await nft.mintPrice();
    await interact("Mint 1 NFT", () =>
      nft.mint(1, { value: mintPrice })
    );
  }

  // Final summary
  console.log("\n========== FINAL STATE ==========");
  console.log(`Token balance: ${ethers.formatEther(await token.balanceOf(user.address))}`);
  console.log(`Staked balance: ${ethers.formatEther(await staking.stakedBalance(user.address))}`);
  console.log(`NFT balance: ${await nft.balanceOf(user.address)}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
