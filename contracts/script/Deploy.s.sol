// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script} from "forge-std/Script.sol";
import {EpochAnchor} from "../EpochAnchor.sol";

/// @notice Broadcasts a new EpochAnchor. Set PRIVATE_KEY and RPC_URL before `forge script`.
contract DeployEpochAnchor is Script {
    function run() external returns (EpochAnchor deployed) {
        uint256 key = vm.envUint("PRIVATE_KEY");
        vm.startBroadcast(key);
        deployed = new EpochAnchor();
        vm.stopBroadcast();
    }
}
