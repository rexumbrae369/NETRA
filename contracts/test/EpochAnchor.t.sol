// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {EpochAnchor} from "../EpochAnchor.sol";

contract EpochAnchorTest is Test {
    EpochAnchor internal anchor;

    function setUp() public {
        anchor = new EpochAnchor();
    }

    function testAnchorStoresRoot() public {
        bytes32 root = keccak256("epoch-1");
        vm.expectEmit(true, false, false, true);
        emit EpochAnchor.Anchored(1, root, block.timestamp);
        anchor.anchor(1, root);
        assertEq(anchor.anchors(1), root);
    }

    function testLaterAnchorReplacesRoot() public {
        bytes32 first = bytes32(uint256(1));
        bytes32 second = bytes32(uint256(2));
        anchor.anchor(7, first);
        anchor.anchor(7, second);
        assertEq(anchor.anchors(7), second);
    }
}
