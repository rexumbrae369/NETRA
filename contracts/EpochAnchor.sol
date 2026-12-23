// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title EpochAnchor
/// @notice Stores one 32-byte Merkle root per evidence epoch. No content is written on-chain.
contract EpochAnchor {
    mapping(uint256 => bytes32) public anchors;

    event Anchored(uint256 indexed epoch, bytes32 root, uint256 timestamp);

    function anchor(uint256 epoch, bytes32 root) external {
        anchors[epoch] = root;
        emit Anchored(epoch, root, block.timestamp);
    }
}
