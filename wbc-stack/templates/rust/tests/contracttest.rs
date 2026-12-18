//! Shared contract test matrix convention (`tests/contracttest.rs`) for any Rust
//! trait with 2 or more implementations (Providers, Backends, Stores, Transports).
//!
//! Invoke `run_iface_contract!(mod_name, factory_fn)` for every concrete implementation
//! so cross-layer features and boundary tuples run under default `cargo test`.

pub trait ContractTarget {
    fn send(&mut self, payload: &str, feature_enabled: bool) -> Result<ContractResult, String>;
}

#[derive(Debug, PartialEq, Eq)]
pub struct ContractResult {
    pub feature_applied: bool,
    pub overflowed: bool,
    pub accounting_ok: bool,
}

pub fn assert_contract<T, F>(factory: F)
where
    T: ContractTarget,
    F: Fn(usize, usize) -> T,
{
    // 1. Feature toggle (disabled and enabled) through the real entry point.
    for enabled in [false, true] {
        let mut target = factory(4, 1024);
        let res = target.send("hello", enabled).expect("send succeeds");
        assert_eq!(res.feature_applied, enabled);
    }

    // 2. N=2 compound operations with synchronous accounting preserved.
    let mut target = factory(4, 1024);
    for _ in 0..2 {
        let res = target.send("item", true).expect("compound item succeeds");
        assert!(res.accounting_ok, "critical accounting must stay synchronous");
    }

    // 3. Cap+1 overflow verifies lossless critical state and explicit overflow signaling.
    let cap_limit = 2;
    let mut target = factory(cap_limit, 1024);
    let mut saw_overflow = false;
    for _ in 0..=cap_limit {
        match target.send("event", false) {
            Ok(res) => {
                assert!(res.accounting_ok, "overflow must not drop synchronous accounting");
                if res.overflowed {
                    saw_overflow = true;
                }
            }
            Err(_) => saw_overflow = true,
        }
    }
    assert!(saw_overflow, "Cap+1 must trigger explicit overflow handling");

    // 4. Max+1 payload limit enforcement.
    let max_bytes = 16;
    let mut target = factory(4, max_bytes);
    let oversized = "x".repeat(max_bytes + 1);
    assert!(
        target.send(&oversized, false).is_err(),
        "Max+1 payload must be rejected or bounded"
    );
}

#[macro_export]
macro_rules! run_iface_contract {
    ($mod_name:ident, $factory:expr) => {
        mod $mod_name {
            use super::*;

            #[test]
            fn shared_contract_matrix() {
                assert_contract($factory);
            }
        }
    };
}
