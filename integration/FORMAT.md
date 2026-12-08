# Identifying Kestrel and Osmium model weights

Both extensions identify single-file model downloads. Each model can be used independently with its own compatible local runtime. Runtime ZIPs, signature files, certificates, documentation and checksums are separate support files. For Hub download statistics the weight paths end in `.kz` or `.dosm`. A matched request does not establish a unique user or successful inference.

## Recognising published Osmium revision 2 files

The [1.5B release](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) uses lowercase `.dosm`. Quick and Compact are independent alternatives for the same underlying weights. The first eight bytes are `44 55 44 5A 4F 53 32 0A`, representing ASCII `DUDZOS2` followed by LF. The 140-byte header uses little-endian integers.

For a bounded metadata preview, check the following before displaying a format label.

| Offset in bytes | Field | Expected relationship |
|---:|---|---|
| 0 | Eight magic bytes | Exact match above |
| 8 | 64-bit directory offset | At least 140 and less than file size |
| 24 | 64-bit file count | Exactly one |
| 40 | 64-bit inner file length | Positive |
| 48 | 64-bit tile count | Inner length divided by 65,536 and rounded up |
| 96 | 64-bit physical length | Actual file size |
| 104 | 32-byte SHA-256 | Digest of all bytes after the header |
| 136 | 32-bit CRC-32 | Standard CRC-32 of the preceding 136 bytes |

Header checks alone identify a candidate. Verify the body digest when the entire payload is available. For an extension badge, no decompression, model loading or execution is needed. This release uses an indexed data region and a compressed directory. An ordinary GGUF reader cannot interpret it. The 2.3 KZ decoder also cannot open these files.

## Original Kestrel weights

DudZ uses lowercase .kz for a standalone Kestrel weight container. Fast and Compact are alternatives. Each contains model metadata, tokenizer and tensors. Neither needs a reference checkpoint. The model file contains data. Execution requires a separate compatible runtime. No custom Python code is loaded from model metadata by the Hub client.

## Recognising the published KZ22 files

A leading GGUF signature alone is ambiguous. KZ22 retains a little-endian GGUF v3 metadata header and logical tensor descriptors. At the aligned tensor data start there is an eight-byte ASCII DUDZKZ22 marker, a little-endian 64-bit entry count and an indexed payload directory. The count must agree with the tensor count. Each 40-byte entry contains four 64-bit fields (logical offset, original length, stored offset, stored length) and two 32-bit layout fields. Stored offsets address bytes in the KZ file. Ordinary GGUF tensor offsets describe the reconstructed file. The final 32 bytes hold the SHA-256 of the reconstructed source. This digest differs from the download digest.

Use the extension plus a bounded structural check for positive identification. Reject inconsistent counts, unsupported variants, overlaps, arithmetic overflow and out-of-range lengths. A short prefix or extension by itself cannot establish validity. Avoid passing a KZ file to an ordinary GGUF loader or renaming it. Do not execute downloaded binaries to identify a file. If bounded metadata inspection is unavailable, display an unverified extension label and a runtime link. No hosted execution is requested.

## Integrity and scope

For either model family, compare the complete file to the corresponding signed release manifest before loading. Verify its detached RSA/SHA-256 signature with the public project certificate. Independently check the DER certificate SHA-256 against the trusted project pin.

```text
47533d3eb7cfb7042405ab3236b0897d595dea8019c594a9878f0dce0b5f544d
```

The certificate is self-issued. A signature establishes consistency with that key. It gives no guarantee of safety, independent author identity or Hub scan completion. Treat third-party containers as untrusted. The native decoder has no independent security audit claimed here. Keep inference on loopback.

The public runtime accepts specifically supported models. Some weights expand during loading and some lookups remain in host memory. File size does not predict total GPU memory. This identification note omits encoder implementation details. For compatibility reports use [Kestrel issues](https://github.com/skidneydudz/Kestrel/issues) and include the release, operating system, hardware and a redacted error.


## Try the bounded header check

Run `python identify.py PATH` from this folder. The helper uses the Python standard library. It reads at most the first 64 MiB of the metadata and directory, without loading tensor payloads or executing a runtime. It recognises both pairs of published files. A candidate label does not validate contents, provenance, safety or compatibility. The synthetic fixtures in `test_identify.py` deliberately contain no real model data. Use the signed hashes for verification.
