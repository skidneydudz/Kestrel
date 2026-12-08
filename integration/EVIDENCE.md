# DudZ Kestrel release evidence

These are developer measurements. Model storage, runtime memory, generation rate and answer quality are separate metrics. No independent benchmark ranking is claimed.

## Osmium 1.5B

The [Osmium model card](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) describes a BF16 DeepSeek and Qwen blend. Both files recover the same merged model. Lossless preservation starts at this merged checkpoint. Merging and BF16 rounding can change the parent models' answers.

| File | Bytes | SHA-256 |
|---|---:|---|
| Merged BF16 GGUF | 3,560,416,320 | `04551537195cd7bded121953c3916e5a4bde830c6451a4145a80f4988408a691` |
| Kestrel-Quick.dosm | 2,317,793,985 | `ee9d4a14ecc15dc2bd3b7f4e1229c6c52ee51a4de8b73a00cff1078976f29b12` |
| Kestrel-Compact.dosm | 2,304,645,347 | `a28063547f9dae66c951ca528d31a7ddcbf455bbfc7f3e6f60fa4a024e9692fa` |

Both files passed individual SHA-256 checks for all 339 original tensors. Separate GPU checks compared 1,310,195,712 projection values. The Quick and Combined profiles reproduced the original texts and stop reasons on 72 local questions, including mistakes. The blend answered 59 correctly under a content rubric that allowed extra explanation. None of its full replies matched the short answer keys when only case and outer whitespace were ignored.

| Test profile | First text, seconds | Prompt tokens/s | Output tokens/s | GPU weight buffer, MiB |
|---|---:|---:|---:|---:|
| Merged BF16 control | 1.338 | 36,971 | 379.19 | 2,944.68 |
| Quick | 1.515 | 37,452 | 398.72 | 2,398.02 |
| Combined on the Compact file | 1.860 | 36,601 | 391.82 | 2,339.45 |

Windows x64, RTX 5090, one request at a time, 4,096-token context. Each row is a median of three fresh development-runtime launches. Files were already cached by the OS. First text includes model verification, startup and the first streamed text. It excludes download, dependency setup, browser rendering and the optional Hub client's extra hash check. GPU weight memory excludes the context and temporary buffers. The original used a 512-token batch. The compressed profiles used 1,024 and skipped a separate warmup. Prompt speed therefore reflects multiple changes. These numbers are specific to the test setup.

## Original Kestrel 2.2 weights

The larger [Kestrel release](https://huggingface.co/jamescaden/Kestrel) packs an already quantized GGUF. KZ reconstruction matched the input file's SHA-256.

| File | Bytes | SHA-256 |
|---|---:|---|
| Kestrel 1.8 GGUF | 13,842,785,024 | `a8b7af699e5ddfe38880bcc8c3bca2b0a977274a588cf5f01e911c041d1d31d3` |
| DudZ-Kestrel-Fast.kz | 13,672,916,705 | `5d84c54c240d3693c527cab7640d4e5848384ba29fd4d45fa1d814e36c0b815d` |
| DudZ-Kestrel-Compact.kz | 13,226,749,358 | `e3e3d1762f4da73a88fbcaac9cb8e7ce177d92d14064bad6700aa22582997d0d` |

See [original measurements](https://huggingface.co/jamescaden/Kestrel/blob/c605e9d2f120303b2852dc8cffe5dba15c3cd14d/BENCHMARKS.md), [Windows and Linux runtime guide](https://huggingface.co/jamescaden/Kestrel/blob/c605e9d2f120303b2852dc8cffe5dba15c3cd14d/PORTABLE.md) and [signed checksums](https://huggingface.co/jamescaden/Kestrel/blob/c605e9d2f120303b2852dc8cffe5dba15c3cd14d/SHA256SUMS). The two model families used different workloads and are reported separately. AI assistance was used in development, testing and release preparation.
