import type { HardhatEthersSigner } from '@nomicfoundation/hardhat-ethers/signers';
import { expect } from 'chai';
import { ethers } from 'hardhat';

import type { SimpleToken, SimpleNFT, SimpleStaking, MockERC20 } from '../typechain-types';

const DAY = 24 * 60 * 60;

describe('SimpleToken', () => {
  let token: SimpleToken;
  let owner: HardhatEthersSigner, alice: HardhatEthersSigner, bob: HardhatEthersSigner;

  beforeEach(async () => {
    [owner, alice, bob] = await ethers.getSigners();
    // initialSupply is in whole tokens; the constructor scales it by 10**decimals.
    token = await ethers.deployContract('SimpleToken', ['Simple Token', 'SIMPLE', 1_000_000]);
  });

  describe('Deployment', () => {
    it('Should set the right owner', async () => {
      expect(await token.owner()).to.equal(owner.address);
    });

    it('Should have correct name and symbol', async () => {
      expect(await token.name()).to.equal('Simple Token');
      expect(await token.symbol()).to.equal('SIMPLE');
    });

    it('Should mint initial supply to owner', async () => {
      expect(await token.balanceOf(owner.address)).to.equal(ethers.parseEther('1000000'));
    });
  });

  describe('Minting', () => {
    it('Should allow owner to mint', async () => {
      await token.mint(alice.address, ethers.parseEther('1000'));
      expect(await token.balanceOf(alice.address)).to.equal(ethers.parseEther('1000'));
    });

    it('Should not allow non-owner to mint', async () => {
      await expect(token.connect(alice).mint(alice.address, ethers.parseEther('1000'))).to.be.revertedWithCustomError(
        token,
        'OwnableUnauthorizedAccount'
      );
    });

    it('Should not exceed max supply', async () => {
      await expect(token.mint(alice.address, await token.MAX_SUPPLY())).to.be.revertedWithCustomError(
        token,
        'ExceedsMaxSupply'
      );
    });

    it('Should stop minting for good once finished', async () => {
      await token.finishMinting();
      await expect(token.mint(alice.address, 1n)).to.be.revertedWithCustomError(token, 'MintingIsFinished');
    });
  });

  describe('Burning', () => {
    it('Should allow users to burn their tokens', async () => {
      await token.burn(ethers.parseEther('1000'));
      expect(await token.balanceOf(owner.address)).to.equal(ethers.parseEther('999000'));
    });
  });

  describe('Blocklist', () => {
    it('Should allow owner to blocklist address', async () => {
      await token.addToBlocklist(alice.address);
      expect(await token.blocklist(alice.address)).to.equal(true);
    });

    it('Should prevent blocklisted address from transferring', async () => {
      await token.transfer(alice.address, ethers.parseEther('1000'));
      await token.addToBlocklist(alice.address);

      await expect(token.connect(alice).transfer(bob.address, ethers.parseEther('100'))).to.be.revertedWithCustomError(
        token,
        'AccountBlocked'
      );
    });
  });
});

describe('SimpleNFT', () => {
  const SaleState = { Paused: 0, Whitelist: 1, Public: 2 };
  let nft: SimpleNFT;
  let alice: HardhatEthersSigner;

  beforeEach(async () => {
    [, alice] = await ethers.getSigners();
    nft = await ethers.deployContract('SimpleNFT', ['Simple NFT', 'SNFT', 'ipfs://placeholder/hidden.json']);
  });

  describe('Minting', () => {
    it('Should allow public mint when active', async () => {
      await nft.setSaleState(SaleState.Public);
      await nft.connect(alice).mint(1, { value: await nft.mintPrice() });
      expect(await nft.balanceOf(alice.address)).to.equal(1);
    });

    it('Should not allow mint when paused', async () => {
      await expect(nft.connect(alice).mint(1, { value: await nft.mintPrice() })).to.be.revertedWithCustomError(
        nft,
        'SaleNotActive'
      );
    });

    it('Should not allow mint with insufficient payment', async () => {
      await nft.setSaleState(SaleState.Public);
      await expect(nft.connect(alice).mint(1, { value: ethers.parseEther('0.001') })).to.be.revertedWithCustomError(
        nft,
        'InsufficientPayment'
      );
    });

    it('Should cap mints per wallet', async () => {
      await nft.setSaleState(SaleState.Public);
      const max = await nft.MAX_PER_WALLET();
      await expect(
        nft.connect(alice).mint(max + 1n, { value: (await nft.mintPrice()) * (max + 1n) })
      ).to.be.revertedWithCustomError(nft, 'MaxPerWalletReached');
    });
  });

  describe('Reveal', () => {
    it("Should show the hidden URI until revealed, then the token's URI", async () => {
      await nft.setSaleState(SaleState.Public);
      await nft.mint(1, { value: await nft.mintPrice() });
      expect(await nft.tokenURI(0)).to.equal('ipfs://placeholder/hidden.json');

      await nft.reveal('ipfs://revealed/');
      expect(await nft.tokenURI(0)).to.equal('ipfs://revealed/0.json');
    });
  });
});

describe('SimpleStaking', () => {
  const REWARDS = ethers.parseEther('7000');
  let staking: SimpleStaking;
  let stakingToken: MockERC20;
  let rewardToken: MockERC20;
  let owner: HardhatEthersSigner, alice: HardhatEthersSigner;

  beforeEach(async () => {
    [owner, alice] = await ethers.getSigners();
    stakingToken = await ethers.deployContract('MockERC20', ['Staking Token', 'STK', 18]);
    rewardToken = await ethers.deployContract('MockERC20', ['Reward Token', 'RWD', 18]);
    staking = await ethers.deployContract('SimpleStaking', [
      await stakingToken.getAddress(),
      await rewardToken.getAddress(),
    ]);

    await stakingToken.mint(alice.address, ethers.parseEther('10000'));
    await stakingToken.connect(alice).approve(staking, ethers.MaxUint256);

    // Fund a 7-day reward period; notifyRewardAmount pulls the tokens from the owner.
    await rewardToken.mint(owner.address, REWARDS);
    await rewardToken.approve(staking, REWARDS);
    await staking.setRewardsDuration(7 * DAY);
    await staking.notifyRewardAmount(REWARDS);
  });

  describe('Staking', () => {
    it('Should allow staking', async () => {
      await staking.connect(alice).stake(ethers.parseEther('100'));
      expect(await staking.balanceOf(alice.address)).to.equal(ethers.parseEther('100'));
    });

    it('Should update total staked', async () => {
      await staking.connect(alice).stake(ethers.parseEther('100'));
      expect(await staking.totalStaked()).to.equal(ethers.parseEther('100'));
    });

    it('Should reject zero stakes', async () => {
      await expect(staking.connect(alice).stake(0)).to.be.revertedWithCustomError(staking, 'ZeroAmount');
    });
  });

  describe('Rewards', () => {
    it('Should accrue rewards over time', async () => {
      await staking.connect(alice).stake(ethers.parseEther('100'));
      await ethers.provider.send('evm_increaseTime', [DAY]);
      await ethers.provider.send('evm_mine', []);
      expect(await staking.earned(alice.address)).to.be.gt(0);
    });
  });

  describe('Withdrawing', () => {
    it('Should allow withdrawal', async () => {
      await staking.connect(alice).stake(ethers.parseEther('100'));
      await staking.connect(alice).withdraw(ethers.parseEther('50'));
      expect(await staking.balanceOf(alice.address)).to.equal(ethers.parseEther('50'));
    });

    it('Should withdraw everything and pay rewards on exit', async () => {
      await staking.connect(alice).stake(ethers.parseEther('100'));
      await ethers.provider.send('evm_increaseTime', [DAY]);
      await ethers.provider.send('evm_mine', []);

      await staking.connect(alice).exit();
      expect(await staking.balanceOf(alice.address)).to.equal(0);
      expect(await stakingToken.balanceOf(alice.address)).to.equal(ethers.parseEther('10000'));
      expect(await rewardToken.balanceOf(alice.address)).to.be.gt(0);
    });
  });
});
