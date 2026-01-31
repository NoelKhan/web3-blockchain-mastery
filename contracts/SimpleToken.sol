// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Burnable.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title SimpleToken
 * @notice A full-featured ERC20 token with minting, burning, and permit functionality
 * @dev Includes common patterns for production tokens
 */
contract SimpleToken is ERC20, ERC20Burnable, ERC20Permit, Ownable {
    /// @notice Maximum supply that can ever be minted
    uint256 public constant MAX_SUPPLY = 1_000_000_000 * 10**18; // 1 billion tokens
    
    /// @notice Whether minting is permanently disabled
    bool public mintingFinished;
    
    /// @notice Addresses that are blocked from transferring
    mapping(address => bool) public blocklist;
    
    // Events
    event MintingFinished();
    event AddedToBlocklist(address indexed account);
    event RemovedFromBlocklist(address indexed account);
    
    // Errors
    error MintingIsFinished();
    error ExceedsMaxSupply(uint256 requested, uint256 available);
    error AccountBlocked(address account);
    error ZeroAddress();
    
    /**
     * @notice Deploy the token with initial supply to deployer
     * @param name_ Token name
     * @param symbol_ Token symbol
     * @param initialSupply_ Initial supply to mint (in whole tokens)
     */
    constructor(
        string memory name_,
        string memory symbol_,
        uint256 initialSupply_
    ) ERC20(name_, symbol_) ERC20Permit(name_) Ownable(msg.sender) {
        if (initialSupply_ > 0) {
            _mint(msg.sender, initialSupply_ * 10**decimals());
        }
    }
    
    /**
     * @notice Mint new tokens to an address
     * @param to Recipient address
     * @param amount Amount to mint (in wei)
     */
    function mint(address to, uint256 amount) external onlyOwner {
        if (mintingFinished) revert MintingIsFinished();
        if (to == address(0)) revert ZeroAddress();
        
        uint256 newSupply = totalSupply() + amount;
        if (newSupply > MAX_SUPPLY) {
            revert ExceedsMaxSupply(amount, MAX_SUPPLY - totalSupply());
        }
        
        _mint(to, amount);
    }
    
    /**
     * @notice Permanently disable minting
     * @dev Cannot be undone!
     */
    function finishMinting() external onlyOwner {
        mintingFinished = true;
        emit MintingFinished();
    }
    
    /**
     * @notice Add an address to the blocklist
     * @param account Address to block
     */
    function addToBlocklist(address account) external onlyOwner {
        if (account == address(0)) revert ZeroAddress();
        blocklist[account] = true;
        emit AddedToBlocklist(account);
    }
    
    /**
     * @notice Remove an address from the blocklist
     * @param account Address to unblock
     */
    function removeFromBlocklist(address account) external onlyOwner {
        blocklist[account] = false;
        emit RemovedFromBlocklist(account);
    }
    
    /**
     * @notice Check remaining mintable supply
     * @return Available tokens that can still be minted
     */
    function remainingMintableSupply() external view returns (uint256) {
        if (mintingFinished) return 0;
        return MAX_SUPPLY - totalSupply();
    }
    
    /**
     * @dev Override _update to enforce blocklist
     */
    function _update(
        address from,
        address to,
        uint256 amount
    ) internal virtual override {
        if (blocklist[from]) revert AccountBlocked(from);
        if (blocklist[to]) revert AccountBlocked(to);
        
        super._update(from, to, amount);
    }
}
