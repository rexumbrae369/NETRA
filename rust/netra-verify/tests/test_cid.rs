use netra_verify::recompute_cid;

#[test]
fn documented_empty_vector() {
    assert_eq!(
        recompute_cid(b""),
        "bafkreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku"
    );
}

#[test]
fn documented_hello_world_vector() {
    assert_eq!(
        recompute_cid(b"hello world"),
        "bafkreifzjut3te2nhyekklss27nh3k72ysco7y32koao5eei66wof36n5e"
    );
}

#[test]
fn cid_changes_when_a_byte_changes() {
    let left = recompute_cid(b"affidavit-v1");
    let right = recompute_cid(b"affidavit-v2");
    assert_ne!(left, right);
    assert!(left.starts_with("bafkrei"));
    assert!(right.starts_with("bafkrei"));
}
