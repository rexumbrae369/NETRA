//! On-chain epoch anchor check. Equality is constant-time.
//!
//! The ethers-rs client reads `EpochAnchor.anchors(epoch)` from a configured RPC.
//! A file-backed client is used when no chain is configured (local epoch files).

use serde::{Deserialize, Serialize};
use std::fs;
use std::path::Path;
use subtle::ConstantTimeEq;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum AnchorError {
    #[error("anchor io: {0}")]
    Io(String),
    #[error("anchor rpc: {0}")]
    Rpc(String),
    #[error("anchor decode: {0}")]
    Decode(String),
}

pub fn verify_anchor(root: [u8; 32], onchain_root: [u8; 32]) -> bool {
    bool::from(root.ct_eq(&onchain_root))
}

pub trait AnchorClient {
    fn anchor_root(&self, epoch: u64) -> Result<[u8; 32], AnchorError>;
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpochRecord {
    pub epoch: u64,
    pub root: String,
    pub chain_tx: String,
    pub block_number: u64,
    pub timestamp: String,
}

pub struct FileAnchorClient {
    pub path: std::path::PathBuf,
}

impl FileAnchorClient {
    pub fn new(path: impl Into<std::path::PathBuf>) -> Self {
        Self { path: path.into() }
    }
}

impl AnchorClient for FileAnchorClient {
    fn anchor_root(&self, epoch: u64) -> Result<[u8; 32], AnchorError> {
        let raw = fs::read_to_string(&self.path).map_err(|e| AnchorError::Io(e.to_string()))?;
        let record: EpochRecord =
            serde_json::from_str(&raw).map_err(|e| AnchorError::Decode(e.to_string()))?;
        if record.epoch != epoch {
            return Err(AnchorError::Decode(format!(
                "file epoch {} != requested {epoch}",
                record.epoch
            )));
        }
        parse_root_hex(&record.root)
    }
}

pub fn write_epoch_file(path: &Path, record: &EpochRecord) -> Result<(), AnchorError> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| AnchorError::Io(e.to_string()))?;
    }
    let body = serde_json::to_string_pretty(record).map_err(|e| AnchorError::Decode(e.to_string()))?;
    fs::write(path, body).map_err(|e| AnchorError::Io(e.to_string()))?;
    Ok(())
}

pub fn parse_root_hex(hex_str: &str) -> Result<[u8; 32], AnchorError> {
    let stripped = hex_str.trim().trim_start_matches("0x");
    let bytes = hex::decode(stripped).map_err(|e| AnchorError::Decode(e.to_string()))?;
    if bytes.len() != 32 {
        return Err(AnchorError::Decode(format!(
            "root must be 32 bytes, got {}",
            bytes.len()
        )));
    }
    let mut out = [0u8; 32];
    out.copy_from_slice(&bytes);
    Ok(out)
}

#[cfg(all(feature = "onchain", not(target_arch = "wasm32")))]
mod ethers_client {
    use super::{AnchorClient, AnchorError};
    use ethers::prelude::*;
    use std::sync::Arc;

    abigen!(
        IEpochAnchor,
        r#"[function anchors(uint256 epoch) external view returns (bytes32)]"#
    );

    pub struct EthersAnchorClient {
        contract: IEpochAnchor<Provider<Http>>,
        runtime: tokio::runtime::Runtime,
    }

    impl EthersAnchorClient {
        pub fn connect(rpc_url: &str, contract: &str) -> Result<Self, AnchorError> {
            let provider = Provider::<Http>::try_from(rpc_url)
                .map_err(|err| AnchorError::Rpc(err.to_string()))?;
            let address = contract
                .parse::<Address>()
                .map_err(|err| {
                    AnchorError::Decode(err.to_string())
                })?;
            let contract = IEpochAnchor::new(address, Arc::new(provider));
            let runtime = tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
                .map_err(|err| AnchorError::Rpc(err.to_string()))?;
            Ok(Self { contract, runtime })
        }
    }

    impl AnchorClient for EthersAnchorClient {
        fn anchor_root(&self, epoch: u64) -> Result<[u8; 32], AnchorError> {
            let call = self.contract.anchors(U256::from(epoch));
            let value: [u8; 32] = self
                .runtime
                .block_on(call.call())
                .map_err(|err| AnchorError::Rpc(err.to_string()))?;
            Ok(value)
        }
    }
}

#[cfg(all(feature = "onchain", not(target_arch = "wasm32")))]
pub use ethers_client::EthersAnchorClient;
