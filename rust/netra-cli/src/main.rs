use clap::{Parser, Subcommand};
use netra_verify::{
    leaf_from_cid, parse_root_hex, propagate_confidence, recompute_cid, sha256, verify_anchor,
    verify_merkle_proof, MerkleProof, MerkleTree,
};
use std::fs;
use std::path::PathBuf;
use std::process::ExitCode;

#[derive(Parser)]
#[command(name = "netra", about = "NETRA evidence verifier")]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Print the CIDv1 of a file or of stdin bytes passed with --text.
    Cid {
        #[arg(long)]
        file: Option<PathBuf>,
        #[arg(long)]
        text: Option<String>,
    },
    /// Build a Merkle root over CID leaves, one CID per line.
    Merkle {
        #[arg(long)]
        cids: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Verify one leaf proof against a root and an anchor root.
    Verify {
        #[arg(long)]
        cid: String,
        #[arg(long)]
        proof: PathBuf,
        #[arg(long)]
        root: String,
        #[arg(long)]
        anchor: String,
        #[arg(long, default_value_t = 0.0)]
        claim: f64,
        #[arg(long, default_value = "")]
        edges: String,
        #[arg(long, default_value_t = 0.85)]
        gamma: f64,
    },
    /// Print decayed path confidence.
    Decay {
        #[arg(long)]
        claim: f64,
        #[arg(long)]
        edges: String,
        #[arg(long, default_value_t = 0.85)]
        gamma: f64,
    },
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    match run(cli) {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("netra: {err}");
            ExitCode::from(1)
        }
    }
}

fn run(cli: Cli) -> Result<(), String> {
    match cli.command {
        Command::Cid { file, text } => {
            let bytes = match (file, text) {
                (Some(path), _) => fs::read(path).map_err(|e| e.to_string())?,
                (None, Some(text)) => text.into_bytes(),
                (None, None) => return Err("pass --file or --text".into()),
            };
            println!("{}", recompute_cid(&bytes));
            println!("{}", hex::encode(sha256(&bytes)));
        }
        Command::Merkle { cids, out } => {
            let raw = fs::read_to_string(cids).map_err(|e| e.to_string())?;
            let leaves: Vec<[u8; 32]> = raw
                .lines()
                .map(str::trim)
                .filter(|line| !line.is_empty())
                .map(leaf_from_cid)
                .collect();
            let tree = MerkleTree::from_leaves(leaves.clone());
            let proofs: Vec<_> = (0..leaves.len())
                .map(|index| {
                    let proof = tree.prove(index).expect("index in range");
                    serde_json::json!({
                        "leaf_index": proof.leaf_index,
                        "path_bits": proof.path_bits,
                        "siblings": proof.siblings.iter().map(hex::encode).collect::<Vec<_>>(),
                    })
                })
                .collect();
            let body = serde_json::json!({
                "root": hex::encode(tree.root),
                "proofs": proofs,
            });
            let text = serde_json::to_string_pretty(&body).map_err(|e| e.to_string())?;
            if let Some(path) = out {
                if let Some(parent) = path.parent() {
                    fs::create_dir_all(parent).map_err(|e| e.to_string())?;
                }
                fs::write(path, &text).map_err(|e| e.to_string())?;
            } else {
                println!("{text}");
            }
        }
        Command::Verify {
            cid,
            proof,
            root,
            anchor,
            claim,
            edges,
            gamma,
        } => {
            let proof_raw = fs::read_to_string(proof).map_err(|e| e.to_string())?;
            let value: serde_json::Value =
                serde_json::from_str(&proof_raw).map_err(|e| e.to_string())?;
            let siblings = value["siblings"]
                .as_array()
                .ok_or("proof.siblings must be an array")?
                .iter()
                .map(|item| decode_hash(item.as_str().unwrap_or_default()))
                .collect::<Result<Vec<_>, _>>()?;
            let parsed = MerkleProof {
                siblings,
                path_bits: value["path_bits"].as_u64().unwrap_or(0) as u32,
                leaf_index: value["leaf_index"].as_u64().unwrap_or(0) as usize,
            };
            let leaf = leaf_from_cid(&cid);
            let root_bytes = parse_root_hex(&root).map_err(|e| e.to_string())?;
            let anchor_bytes = parse_root_hex(&anchor).map_err(|e| e.to_string())?;
            let merkle_ok = verify_merkle_proof(leaf, &parsed, root_bytes);
            let anchor_ok = verify_anchor(root_bytes, anchor_bytes);
            let edge_confs = parse_edges(&edges);
            let confidence = if merkle_ok && anchor_ok {
                propagate_confidence(claim, &edge_confs, gamma)
            } else {
                0.0
            };
            let status = if !merkle_ok {
                "PROVENANCE_FAIL"
            } else if !anchor_ok {
                "ANCHOR_FAIL"
            } else {
                "SUPPORTED"
            };
            println!(
                "{}",
                serde_json::json!({
                    "status": status,
                    "confidence": confidence,
                    "merkle_ok": merkle_ok,
                    "anchor_ok": anchor_ok,
                })
            );
            if status != "SUPPORTED" {
                return Err(status.into());
            }
        }
        Command::Decay { claim, edges, gamma } => {
            let value = propagate_confidence(claim, &parse_edges(&edges), gamma);
            println!("{value}");
        }
    }
    Ok(())
}

fn parse_edges(raw: &str) -> Vec<f64> {
    if raw.trim().is_empty() {
        return Vec::new();
    }
    raw.split(',')
        .filter_map(|part| part.trim().parse::<f64>().ok())
        .collect()
}

fn decode_hash(hex_str: &str) -> Result<[u8; 32], String> {
    parse_root_hex(hex_str).map_err(|err| err.to_string())
}
