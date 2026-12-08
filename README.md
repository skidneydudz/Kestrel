# Kestrel by DudZ

**New smaller model** · [Kestrel Osmium 1.5B](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) is a separate DeepSeek and Qwen blend. Its 2.305 GB Compact and 2.318 GB Quick files use a dedicated Windows NVIDIA runtime. Choose that release for the smaller model. The downloads below remain the larger Qwen4-based Kestrel.

[Python Hub client and usage](https://github.com/skidneydudz/Kestrel/tree/main/integration) · [How to identify .kz and .dosm files](https://github.com/skidneydudz/Kestrel/blob/main/integration/FORMAT.md)

**[Download runtime 2.3 for Windows, Linux or Docker](https://github.com/skidneydudz/Kestrel/releases/tag/v2.3)** · [Choose one model](https://huggingface.co/jamescaden/Kestrel/tree/main) · [Installation and measured speeds](./PORTABLE.md)

Kestrel runs a fine-tuned, mixed-precision derivative of Qwen4-35B-A3B locally. Runtime 2.3 reads the same Fast and Compact files as 2.2. It adds x64 CUDA packages and adjustable GPU offload. No separate base model is required. The compression encoder remains private.

The portable CUDA tests ran on an RTX 5090 with Windows 11 and Ubuntu 24.04 under WSL2. All four model and operating system combinations matched 12/12 reference replies and 24/24 output hashes. [Inspect the measurements](./portable-results.json) or [submit your own](https://github.com/skidneydudz/Kestrel/issues/new?template=benchmark.md).

## Original Windows 2.2 measurements

| RTX 5090 results | Fast | Compact | Original Kestrel 1.8 |
|---|---:|---:|---:|
| Model size | 13.673 GB | 13.227 GB | 13.843 GB |
| GPU weight buffers | 9.886 GiB | 9.886 GiB | 9.933 GiB |
| Sampled extra GPU memory | 10.772 GiB | 10.772 GiB | 10.815 GiB |
| Cached readiness | 2.42 s | 6.04 s | 3.16 s |
| Short decode | 268.2 tokens/s | 266.2 tokens/s | 272.1 tokens/s |
| Long decode | 307.2 tokens/s | 308.5 tokens/s | 314.9 tokens/s |

**Fast** is the everyday choice. **Compact** saves another 446 MB. The original is included here for comparison. Both compressed formats traded a little decode speed for smaller files. Host lookup data also uses system RAM.

These are local development medians over three fresh server processes on one RTX 5090 with an SSD, a 4,096-token context and a single slot. Readiness excludes downloads, verification and first generation. Hard drives can be much slower. The custom CUDA backend targets SM120a. Other hardware is unverified.

## Original Windows 2.2 setup

1. Open [Hugging Face](https://huggingface.co/jamescaden/Kestrel/tree/main) and download `Kestrel-Windows.zip` plus **one** `.kz` file. See the [signed download check](https://huggingface.co/jamescaden/Kestrel/blob/main/SETUP.md) before running the software.
2. Extract the ZIP to a writable SSD folder and put the model beside `Run-Kestrel.cmd`.
3. Run the launcher. First setup verifies the weights and downloads pinned CUDA libraries unless supplied offline.
4. Visit [local chat](http://127.0.0.1:8080/) when ready. Keep the server on loopback. Press Ctrl+C to stop.

The KZ22 files need the supplied runtime. Stock GGUF readers cannot load them directly. This release is text-only.

## What did compression preserve?

Both layouts reconstructed the same **already quantized** GGUF byte for byte in local checks. Each reproduced the original final text and finish status on all 2,070 test questions, including its errors.

| Test | Correct |
|---|---:|
| Held skills | 216 / 240 |
| Workshop diagnostic | 167 / 200 |
| GSM8K, strict final answer | 1,254 / 1,319 |
| MATH-500, integer references only | 257 / 311 |

These results do not establish preservation relative to full-precision Qwen. Some questions were used during development. Pretraining overlap is unknown. See [methods and limitations](https://huggingface.co/jamescaden/Kestrel/blob/main/BENCHMARKS.md).

## Original 2.2 private download check

Before publication, DudZ downloaded the private Hub revision into a fresh folder and verified all 14 files. Each layout was launched separately with the downloaded runtime. Each reproduced 12/12 reference replies and 24/24 benchmark hashes. See the [single-run timings](./download-test.json). These checks were performed by the developer.

## Help verify the results

Independent measurements are welcome, including slower results and failed launches. The Python benchmark uses only the standard library and the local server. It never uploads results. It measures forced generation throughput and checks output hashes. It does not grade knowledge.

With Python 3.10 or later, start a fresh default server, leave the chat idle and run the following in this repository. Choose the model label that matches the file you started.

```powershell
python benchmark.py --model Fast --output fast-run-1.json
```

For Compact use `--model Compact`. Add `--port 8081` if you changed ports. Restart the server for each of three runs, use different output filenames and report the median. The model label is user supplied. Results contain timings, prompt labels and hashes. Review the JSON before sharing.

The benchmark makes two warm-up requests, three rounds of six 129-token outputs, then six 513-token outputs. Short decode averages the six prompt medians. Long decode averages the six longer runs. Decode excludes the first token. Whole-request speed includes the prompt and local request overhead. Hash differences can reflect hardware or decoding changes and do not directly measure accuracy.

[Share results or report a problem](https://github.com/skidneydudz/Kestrel/issues/new?template=benchmark.md). Include GPU, driver, RAM, Windows version, model, settings and whether the file was already cached. Do not post private prompts, access tokens or unredacted logs.

## Credits

DudZ is the derivative author. The base model is [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B). The inference runtime builds on [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/b13007). Development and release preparation used AI assistance. Measurements are self-reported. This repository contains the public benchmark and documentation. Runtime licences and third-party notices accompany the downloads.


The release downloads have their own checksum list. Keep them in a separate folder from this benchmark checkout. In this checkout, the detached SHA256SUMS.sig signs SHA256SUMS using the self-issued DudZ RSA project certificate. Check its fingerprint against the model card. This verifies file integrity and does not independently establish identity.
