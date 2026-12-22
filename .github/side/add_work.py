"""Give the benchmark server a `--work=N` option: its plaintext handler first computes N rounds."""

import sys
from pathlib import Path

path = Path(sys.argv[1])
source = path.read_text()
for old, new in (
    ("""    let mut app = App::new();
    app.get(b"/plaintext", |_, _| Response::text("Hello, World!"))?;
""", """    let mut rounds = 0u64;
    let mut options = std::env::args();
    let _ = options.next_bytes();
    if let Some(option) = options.next_bytes() {
        for digit in option {
            if *digit >= b'0' && *digit <= b'9' { rounds = rounds * 10 + u64::from(*digit - b'0'); }
        }
    }
    let mut app = App::new();
    app.get(b"/plaintext", move |_, _| {
        let mut mixed = 1u64;
        for round in 0..rounds { mixed = std::hint::black_box(mixed.wrapping_mul(31).wrapping_add(round)); }
        Response::text("Hello, World!")
    })?;
"""),
    ("""        if option != b"--backlog=4096" || args.next_bytes().is_some() {
            return Err(io::ErrorKind::InvalidInput.into());
        }
        config.listen_backlog = 4096;
""", """        if option == b"--backlog=4096" { config.listen_backlog = 4096; }
"""),
):
    assert source.count(old) == 1, old
    source = source.replace(old, new)
path.write_text(source)
