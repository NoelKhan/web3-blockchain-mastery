// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Enumerable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Strings.sol";
import "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";

/**
 * @title SimpleNFT
 * @notice A full-featured NFT collection with whitelist minting, reveals, and royalties
 */
contract SimpleNFT is ERC721, ERC721URIStorage, ERC721Enumerable, Ownable {
    using Strings for uint256;
    
    // ═══════════════════════════════════════════════════════════════
    // STATE VARIABLES
    // ═══════════════════════════════════════════════════════════════
    
    /// @notice Maximum number of NFTs that can be minted
    uint256 public constant MAX_SUPPLY = 10000;
    
    /// @notice Maximum mints per wallet in public sale
    uint256 public constant MAX_PER_WALLET = 5;
    
    /// @notice Price for public mint
    uint256 public mintPrice = 0.05 ether;
    
    /// @notice Price for whitelist mint
    uint256 public whitelistPrice = 0.03 ether;
    
    /// @notice Counter for minted tokens
    uint256 private _tokenIdCounter;
    
    /// @notice Base URI for metadata
    string public baseURI;
    
    /// @notice URI shown before reveal
    string public hiddenURI;
    
    /// @notice Whether collection is revealed
    bool public revealed;
    
    /// @notice Sale state
    enum SaleState { Paused, Whitelist, Public }
    SaleState public saleState;
    
    /// @notice Merkle root for whitelist verification
    bytes32 public merkleRoot;
    
    /// @notice Track mints per wallet
    mapping(address => uint256) public walletMints;
    
    /// @notice Track whitelist claims
    mapping(address => bool) public whitelistClaimed;
    
    // Events
    event SaleStateChanged(SaleState newState);
    event Revealed(string newBaseURI);
    event PriceUpdated(uint256 newMintPrice, uint256 newWhitelistPrice);
    
    // Errors
    error SaleNotActive();
    error NotWhitelisted();
    error AlreadyClaimed();
    error MaxSupplyReached();
    error MaxPerWalletReached();
    error InsufficientPayment();
    error WithdrawFailed();
    error ZeroQuantity();
    
    // ═══════════════════════════════════════════════════════════════
    // CONSTRUCTOR
    // ═══════════════════════════════════════════════════════════════
    
    constructor(
        string memory name_,
        string memory symbol_,
        string memory hiddenURI_
    ) ERC721(name_, symbol_) Ownable(msg.sender) {
        hiddenURI = hiddenURI_;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MINTING FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    /**
     * @notice Mint NFTs during public sale
     * @param quantity Number of NFTs to mint
     */
    function mint(uint256 quantity) external payable {
        if (saleState != SaleState.Public) revert SaleNotActive();
        if (quantity == 0) revert ZeroQuantity();
        if (_tokenIdCounter + quantity > MAX_SUPPLY) revert MaxSupplyReached();
        if (walletMints[msg.sender] + quantity > MAX_PER_WALLET) revert MaxPerWalletReached();
        if (msg.value < mintPrice * quantity) revert InsufficientPayment();
        
        walletMints[msg.sender] += quantity;
        
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, _tokenIdCounter);
            _tokenIdCounter++;
        }
    }
    
    /**
     * @notice Mint NFT during whitelist sale
     * @param merkleProof Proof of whitelist inclusion
     */
    function whitelistMint(bytes32[] calldata merkleProof) external payable {
        if (saleState != SaleState.Whitelist) revert SaleNotActive();
        if (whitelistClaimed[msg.sender]) revert AlreadyClaimed();
        if (_tokenIdCounter >= MAX_SUPPLY) revert MaxSupplyReached();
        if (msg.value < whitelistPrice) revert InsufficientPayment();
        
        // Verify merkle proof
        bytes32 leaf = keccak256(bytes.concat(keccak256(abi.encode(msg.sender))));
        if (!MerkleProof.verify(merkleProof, merkleRoot, leaf)) {
            revert NotWhitelisted();
        }
        
        whitelistClaimed[msg.sender] = true;
        
        _safeMint(msg.sender, _tokenIdCounter);
        _tokenIdCounter++;
    }
    
    /**
     * @notice Owner can mint for giveaways/team
     * @param to Recipient address
     * @param quantity Number to mint
     */
    function ownerMint(address to, uint256 quantity) external onlyOwner {
        if (_tokenIdCounter + quantity > MAX_SUPPLY) revert MaxSupplyReached();
        
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(to, _tokenIdCounter);
            _tokenIdCounter++;
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADMIN FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function setSaleState(SaleState state_) external onlyOwner {
        saleState = state_;
        emit SaleStateChanged(state_);
    }
    
    function setMerkleRoot(bytes32 merkleRoot_) external onlyOwner {
        merkleRoot = merkleRoot_;
    }
    
    function setPrices(uint256 mintPrice_, uint256 whitelistPrice_) external onlyOwner {
        mintPrice = mintPrice_;
        whitelistPrice = whitelistPrice_;
        emit PriceUpdated(mintPrice_, whitelistPrice_);
    }
    
    function reveal(string memory baseURI_) external onlyOwner {
        baseURI = baseURI_;
        revealed = true;
        emit Revealed(baseURI_);
    }
    
    function setHiddenURI(string memory hiddenURI_) external onlyOwner {
        hiddenURI = hiddenURI_;
    }
    
    function withdraw() external onlyOwner {
        (bool success,) = owner().call{value: address(this).balance}("");
        if (!success) revert WithdrawFailed();
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function tokenURI(uint256 tokenId) public view override(ERC721, ERC721URIStorage) returns (string memory) {
        _requireOwned(tokenId);
        
        if (!revealed) {
            return hiddenURI;
        }
        
        return string(abi.encodePacked(baseURI, tokenId.toString(), ".json"));
    }
    
    function totalMinted() external view returns (uint256) {
        return _tokenIdCounter;
    }
    
    function remainingSupply() external view returns (uint256) {
        return MAX_SUPPLY - _tokenIdCounter;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // REQUIRED OVERRIDES
    // ═══════════════════════════════════════════════════════════════
    
    function _update(address to, uint256 tokenId, address auth)
        internal
        override(ERC721, ERC721Enumerable)
        returns (address)
    {
        return super._update(to, tokenId, auth);
    }

    function _increaseBalance(address account, uint128 value)
        internal
        override(ERC721, ERC721Enumerable)
    {
        super._increaseBalance(account, value);
    }

    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721Enumerable, ERC721URIStorage)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
