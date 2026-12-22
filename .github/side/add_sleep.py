"""Give the benchmark server a `--sleep-us=N` option for its plaintext handler."""

import sys
from pathlib import Path

path = Path(sys.argv[1])
source = path.read_text()
for old, new in (
    ("""    let mut app = App::new();
    app.get(b"/plaintext", |_, _| Response::text("Hello, World!"))?;
""", """    let mut micros = 0u64;
    let mut options = std::env::args();
    let _ = options.next_bytes();
    if let Some(option) = options.next_bytes() {
        for digit in option {
            if *digit >= b'0' && *digit <= b'9' { micros = micros * 10 + u64::from(*digit - b'0'); }
        }
    }
    let mut app = App::new();
    app.get(b"/plaintext", move |_, _| {
        if micros != 0 { thread::sleep(Duration::from_micros(micros)); }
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
