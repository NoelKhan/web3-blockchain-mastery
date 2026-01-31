import { expect } from "chai";
import { ethers } from "hardhat";
import { SimpleToken, SimpleNFT, SimpleStaking } from "../typechain-types";

describe("SimpleToken", function () {
  let token: SimpleToken;
  let owner: any, alice: any, bob: any;

  beforeEach(async function () {
    [owner, alice, bob] = await ethers.getSigners();
    
    const SimpleToken = await ethers.getContractFactory("SimpleToken");
    token = await SimpleToken.deploy();
    await token.waitForDeployment();
  });

  describe("Deployment", function () {
    it("Should set the right owner", async function () {
      expect(await token.owner()).to.equal(owner.address);
    });

    it("Should have correct name and symbol", async function () {
      expect(await token.name()).to.equal("Simple Token");
      expect(await token.symbol()).to.equal("SIMPLE");
    });

    it("Should mint initial supply to owner", async function () {
      expect(await token.balanceOf(owner.address)).to.equal(
        ethers.parseEther("1000000")
      );
    });
  });

  describe("Minting", function () {
    it("Should allow owner to mint", async function () {
      await token.mint(alice.address, ethers.parseEther("1000"));
      expect(await token.balanceOf(alice.address)).to.equal(
        ethers.parseEther("1000")
      );
    });

    it("Should not allow non-owner to mint", async function () {
      await expect(
        token.connect(alice).mint(alice.address, ethers.parseEther("1000"))
      ).to.be.revertedWithCustomError(token, "OwnableUnauthorizedAccount");
    });

    it("Should not exceed max supply", async function () {
      await expect(
        token.mint(alice.address, ethers.parseEther("100000000"))
      ).to.be.revertedWith("Exceeds max supply");
    });
  });

  describe("Burning", function () {
    it("Should allow users to burn their tokens", async function () {
      await token.burn(ethers.parseEther("1000"));
      expect(await token.balanceOf(owner.address)).to.equal(
        ethers.parseEther("999000")
      );
    });
  });

  describe("Blocklist", function () {
    it("Should allow owner to blocklist address", async function () {
      await token.setBlocklisted(alice.address, true);
      expect(await token.blocklisted(alice.address)).to.be.true;
    });

    it("Should prevent blocklisted address from transferring", async function () {
      await token.transfer(alice.address, ethers.parseEther("1000"));
      await token.setBlocklisted(alice.address, true);
      
      await expect(
        token.connect(alice).transfer(bob.address, ethers.parseEther("100"))
      ).to.be.revertedWith("Address blocklisted");
    });
  });
});

describe("SimpleNFT", function () {
  let nft: SimpleNFT;
  let owner: any, alice: any;

  beforeEach(async function () {
    [owner, alice] = await ethers.getSigners();
    
    const SimpleNFT = await ethers.getContractFactory("SimpleNFT");
    nft = await SimpleNFT.deploy(
      "Simple NFT",
      "SNFT",
      ethers.parseEther("0.01"),
      1000,
      "ipfs://placeholder/"
    );
    await nft.waitForDeployment();
  });

  describe("Minting", function () {
    it("Should allow public mint when active", async function () {
      await nft.setPublicMintActive(true);
      await nft.connect(alice).mint(1, { value: ethers.parseEther("0.01") });
      
      expect(await nft.balanceOf(alice.address)).to.equal(1);
    });

    it("Should not allow mint when paused", async function () {
      await expect(
        nft.connect(alice).mint(1, { value: ethers.parseEther("0.01") })
      ).to.be.revertedWith("Public mint not active");
    });

    it("Should not allow mint with insufficient payment", async function () {
      await nft.setPublicMintActive(true);
      await expect(
        nft.connect(alice).mint(1, { value: ethers.parseEther("0.001") })
      ).to.be.revertedWith("Insufficient payment");
    });
  });

  describe("Reveal", function () {
    it("Should reveal with correct base URI", async function () {
      await nft.setPublicMintActive(true);
      await nft.mint(1, { value: ethers.parseEther("0.01") });
      
      await nft.reveal("ipfs://revealed/");
      expect(await nft.tokenURI(0)).to.equal("ipfs://revealed/0.json");
    });
  });
});

describe("SimpleStaking", function () {
  let staking: SimpleStaking;
  let stakingToken: any;
  let rewardToken: any;
  let owner: any, alice: any;

  beforeEach(async function () {
    [owner, alice] = await ethers.getSigners();
    
    // Deploy mock tokens
    const MockERC20 = await ethers.getContractFactory("MockERC20");
    stakingToken = await MockERC20.deploy("Staking Token", "STK", 18);
    rewardToken = await MockERC20.deploy("Reward Token", "RWD", 18);
    
    // Deploy staking contract
    const SimpleStaking = await ethers.getContractFactory("SimpleStaking");
    staking = await SimpleStaking.deploy(
      await stakingToken.getAddress(),
      await rewardToken.getAddress()
    );
    
    // Setup
    await stakingToken.mint(alice.address, ethers.parseEther("10000"));
    await rewardToken.mint(await staking.getAddress(), ethers.parseEther("100000"));
    await stakingToken.connect(alice).approve(staking, ethers.MaxUint256);
  });

  describe("Staking", function () {
    it("Should allow staking", async function () {
      await staking.connect(alice).stake(ethers.parseEther("100"));
      expect(await staking.stakedBalance(alice.address)).to.equal(
        ethers.parseEther("100")
      );
    });

    it("Should update total staked", async function () {
      await staking.connect(alice).stake(ethers.parseEther("100"));
      expect(await staking.totalStaked()).to.equal(ethers.parseEther("100"));
    });
  });

  describe("Rewards", function () {
    it("Should accrue rewards over time", async function () {
      await staking.connect(alice).stake(ethers.parseEther("100"));
      
      // Advance time
      await ethers.provider.send("evm_increaseTime", [86400]); // 1 day
      await ethers.provider.send("evm_mine", []);
      
      const pending = await staking.pendingRewards(alice.address);
      expect(pending).to.be.gt(0);
    });
  });

  describe("Withdrawing", function () {
    it("Should allow withdrawal", async function () {
      await staking.connect(alice).stake(ethers.parseEther("100"));
      await staking.connect(alice).withdraw(ethers.parseEther("50"));
      
      expect(await staking.stakedBalance(alice.address)).to.equal(
        ethers.parseEther("50")
      );
    });
  });
});
