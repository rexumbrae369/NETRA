"""ctypes bridge to the Rust verifier. The Rust core is the only CID, Merkle, anchor, and decay implementation."""

from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path

from netra.paths import repo_root


class RustCoreError(RuntimeError):
    pass


def _candidates() -> list[Path]:
    env = os.environ.get("NETRA_VERIFY_LIB")
    names = [
        "netra_verify.dll",
        "libnetra_verify.so",
        "libnetra_verify.dylib",
        "netra_verify.so",
    ]
    roots = []
    if env:
        roots.append(Path(env))
    base = repo_root() / "target"
    for profile in ("release", "debug"):
        for name in names:
            roots.append(base / profile / name)
    return roots


def load_library() -> ctypes.CDLL:
    for path in _candidates():
        if path.is_file():
            return ctypes.CDLL(str(path))
    searched = "\n".join(str(path) for path in _candidates())
    raise RustCoreError(
        "Rust verifier library not found. Build it with: cargo build --release -p netra-verify\n"
        + searched
    )


class RustCore:
    def __init__(self, library: ctypes.CDLL | None = None) -> None:
        self.lib = library or load_library()
        self.lib.netra_recompute_cid.argtypes = [
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_size_t,
        ]
        self.lib.netra_recompute_cid.restype = ctypes.c_int
        self.lib.netra_verify_merkle_proof.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_uint32,
            ctypes.c_size_t,
            ctypes.c_void_p,
        ]
        self.lib.netra_verify_merkle_proof.restype = ctypes.c_int
        self.lib.netra_verify_anchor.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        self.lib.netra_verify_anchor.restype = ctypes.c_int
        self.lib.netra_propagate_confidence.argtypes = [
            ctypes.c_double,
            ctypes.POINTER(ctypes.c_double),
            ctypes.c_size_t,
            ctypes.c_double,
        ]
        self.lib.netra_propagate_confidence.restype = ctypes.c_double
        self.lib.netra_sha256.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
        self.lib.netra_sha256.restype = ctypes.c_int

    def recompute_cid(self, data: bytes) -> str:
        source = ctypes.create_string_buffer(data)
        out = ctypes.create_string_buffer(128)
        length = self.lib.netra_recompute_cid(source, len(data), out, len(out))
        if length < 0:
            raise RustCoreError("netra_recompute_cid failed")
        return out.value.decode("ascii")

    def sha256(self, data: bytes) -> bytes:
        source = ctypes.create_string_buffer(data)
        out = ctypes.create_string_buffer(32)
        wrote = self.lib.netra_sha256(source, len(data), out)
        if wrote != 32:
            raise RustCoreError("netra_sha256 failed")
        return out.raw

    def verify_merkle_proof(
        self,
        leaf: bytes,
        siblings: list[bytes],
        path_bits: int,
        leaf_index: int,
        root: bytes,
    ) -> bool:
        if len(leaf) != 32 or len(root) != 32:
            raise RustCoreError("leaf and root must be 32 bytes")
        blob = b"".join(siblings)
        sib = ctypes.create_string_buffer(blob) if blob else ctypes.c_void_p()
        leaf_buf = ctypes.create_string_buffer(leaf)
        root_buf = ctypes.create_string_buffer(root)
        code = self.lib.netra_verify_merkle_proof(
            leaf_buf,
            sib,
            len(siblings),
            path_bits,
            leaf_index,
            root_buf,
        )
        if code < 0:
            raise RustCoreError("netra_verify_merkle_proof rejected the buffers")
        return code == 1

    def verify_anchor(self, root: bytes, onchain_root: bytes) -> bool:
        if len(root) != 32 or len(onchain_root) != 32:
            raise RustCoreError("anchor roots must be 32 bytes")
        left = ctypes.create_string_buffer(root)
        right = ctypes.create_string_buffer(onchain_root)
        code = self.lib.netra_verify_anchor(left, right)
        if code < 0:
            raise RustCoreError("netra_verify_anchor rejected the buffers")
        return code == 1

    def propagate_confidence(self, c_claim: float, edge_confs: list[float], gamma: float = 0.85) -> float:
        if edge_confs:
            array = (ctypes.c_double * len(edge_confs))(*edge_confs)
            pointer = ctypes.cast(array, ctypes.POINTER(ctypes.c_double))
        else:
            pointer = ctypes.POINTER(ctypes.c_double)()
        return float(self.lib.netra_propagate_confidence(c_claim, pointer, len(edge_confs), gamma))


_CORE: RustCore | None = None


def rust_core() -> RustCore:
    global _CORE
    if _CORE is None:
        _CORE = RustCore()
    return _CORE


def rust_available() -> bool:
    try:
        rust_core()
    except RustCoreError:
        return False
    return True


def _platform_note() -> str:
    return sys.platform
