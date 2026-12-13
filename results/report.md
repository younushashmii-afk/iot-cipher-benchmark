# Benchmark report

Simulator: Python on the current Raspberry-Pi-compatible Linux host. Power input: 250.0 mW (estimate). Peak RAM is Python allocation, and flash is a source-size proxy; replace these with MCU map/current measurements on hardware.

| Cipher | us/message | us/block | peak RAM (B) | flash proxy (B) | energy estimate (mJ) |
|---|---:|---:|---:|---:|---:|
| LED-64/64 | 76272.55 | 19068.14 | 1489 | 9376 | 3.8136 |
| LED-64/128 | 117825.37 | 29456.34 | 1489 | 9376 | 5.8913 |
| PRESENT-80 | 74069.94 | 18517.49 | 1053 | 9376 | 3.7035 |
| AES-128 | 117.98 | 58.99 | 909 | 9376 | 0.0059 |
