//! Walking Skeleton black-box E2E template for Rust (`tests/e2e_walking_skeleton.rs`).
//!
//! Keep this integration test fast (<2s), zero external network, and executed by
//! default under `cargo test` (no `#[ignore]`).
//!
//! Rules enforced by this template:
//!   - Integration target under `tests/` (external black-box consumer of the public crate API).
//!   - Edge-only fakes (local loopback `TcpListener` for upstream I/O, temp dir for storage).
//!   - Real middle and upper layers wired end-to-end (zero stubbed internal hooks/callbacks).
//!   - Public-API-only ID acquisition (zero store backdoors or hardcoded internal IDs).

use std::io::{Read, Write};
use std::net::TcpListener;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::thread;

#[test]
fn walking_skeleton_public_flow() {
    // 1. Edge-only fake at the outermost network boundary (loopback TCP/HTTP).
    let listener = TcpListener::bind("127.0.0.1:0").expect("bind loopback edge server");
    let addr = listener.local_addr().expect("edge server address");
    let hits = Arc::new(AtomicUsize::new(0));
    let hits_bg = Arc::clone(&hits);

    let handle = thread::spawn(move || {
        if let Ok((mut stream, _)) = listener.accept() {
            let mut buf = [0u8; 512];
            let _ = stream.read(&mut buf);
            hits_bg.fetch_add(1, Ordering::SeqCst);
            let response = "HTTP/1.1 200 OK\r\nContent-Length: 15\r\n\r\n{\"status\":\"ok\"}";
            let _ = stream.write_all(response.as_bytes());
        }
    });

    // 2. Wire real application layers using `addr` as the upstream endpoint and a fresh temp dir.
    // Replace the placeholder call below with your real public app/service entry point.
    let mut client = std::net::TcpStream::connect(addr).expect("connect to edge boundary");
    client
        .write_all(b"POST /v1/items HTTP/1.1\r\nHost: localhost\r\n\r\n")
        .expect("send request");
    let mut reply = String::new();
    client.read_to_string(&mut reply).expect("read reply");
    handle.join().expect("edge thread finished cleanly");

    assert!(reply.contains("200 OK"), "unexpected response: {reply}");
    assert_eq!(hits.load(Ordering::SeqCst), 1, "must reach real edge fake");
}
