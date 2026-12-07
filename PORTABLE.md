# DudZ Kestrel runtime 2.3

Run the existing Kestrel 2.2 text model on a Windows or Linux x64 computer with an NVIDIA GPU. The model files are unchanged. Existing users only need a new runtime. First-time users should download [Fast (13.673 GB)](https://huggingface.co/jamescaden/Kestrel/resolve/main/DudZ-Kestrel-Fast.kz?download=true) or [Compact (13.227 GB)](https://huggingface.co/jamescaden/Kestrel/resolve/main/DudZ-Kestrel-Compact.kz?download=true). Both layouts use the same quantized weights.

## Choose one runtime

| Platform | Download | Requirements |
|---|---|---|
| Windows x64 | [CUDA ZIP](https://huggingface.co/jamescaden/Kestrel/resolve/main/Kestrel-Windows-x64-cuda-13.5.zip?download=true) | Current NVIDIA driver compatible with CUDA 13.5 and Microsoft Visual C++ x64 runtime |
| Linux x64 | [CUDA archive](https://huggingface.co/jamescaden/Kestrel/resolve/main/Kestrel-Linux-x64-cuda-13.5.tar.gz?download=true) | Ubuntu 24.04 or compatible, Python 3.10+, libgomp1, OpenSSL 3 and compatible NVIDIA driver |
| Docker on x64 | [Saved image](https://huggingface.co/jamescaden/Kestrel/resolve/main/Kestrel-Docker-x64.tar.gz?download=true) | Docker, compatible NVIDIA drivers and GPU access configured for Docker |

Tested on an RTX 5090 with Windows 11 and Ubuntu 24.04 under WSL2. The binaries include GPU targets for RTX 30, 40 and 50 series. Other cards and native Linux installations need independent testing. **DGX Spark uses ARM64 and cannot use these x64 packages natively.** This release excludes ARM64, AMD Vulkan and Apple builds. Some bundled preview notes describe those development targets. Use this page for the published compatibility list.

## Verify before running

Download [SHA256SUMS](https://huggingface.co/jamescaden/Kestrel/resolve/main/SHA256SUMS), [its signature](https://huggingface.co/jamescaden/Kestrel/resolve/main/SHA256SUMS.sig) and [DudZ.cer](https://huggingface.co/jamescaden/Kestrel/resolve/main/DudZ.cer) beside the unopened archive and model. Use a fresh directory so older files with matching names cannot interfere. Review the verifier and check the certificate fingerprint against a trusted copy. The DudZ project signature is self-issued and checks integrity. It does not independently establish identity or certify software safety.

- On Windows download [Verify-Download.ps1](https://huggingface.co/jamescaden/Kestrel/resolve/main/Verify-Download.ps1) and run `powershell -NoProfile -ExecutionPolicy Bypass -File .\Verify-Download.ps1`.
- On Linux download [verify.py](https://huggingface.co/jamescaden/Kestrel/resolve/main/verify.py) and run `python3 verify.py` with OpenSSL installed. Confirm that both your model and runtime appear in the verified output.

## Start a local chat

Use an SSD and a fresh extraction folder. Allow space for the model, extracted runtime, CUDA libraries and system memory. The first launch downloads and verifies pinned CUDA libraries. After setup you can run offline. The model stays local. Keep the unauthenticated service on loopback. Open http://127.0.0.1:8080/ when ready and press Ctrl+C to stop.

**Windows** — Extract the ZIP, place one model beside Run-Kestrel.cmd and double-click the launcher. Use `Run-Kestrel.cmd -Model Compact` when both files are present. Offline setup accepts the matching b13007 CUDA runtime archive as cuda.zip beside the launcher.

**Linux** — Run these commands from the download directory, replacing the model path as needed.

```sh
tar -xzf Kestrel-Linux-x64-cuda-13.5.tar.gz
cd Kestrel-Linux-x64-cuda-13.5
python3 run.py ../DudZ-Kestrel-Fast.kz
```

For offline setup add `--cuda-archive /path/to/archive.tar.gz` using the dependency listed in cuda.json. The launcher checks the model on each start.

**Docker** — Put one model in a directory containing only the files the container should read. Replace the absolute path below. The image contains no model weights. Use a trusted Docker network because the service listens on all interfaces inside the container.

```sh
docker load -i Kestrel-Docker-x64.tar.gz
docker run --rm --gpus all -p 127.0.0.1:8080:8080 \
  -v "/absolute/path/to/models:/models:ro" \
  -v kestrel-cache:/home/ubuntu/.cache \
  dudz/kestrel:portable-x64 /models/DudZ-Kestrel-Fast.kz
```

The named volume retains CUDA dependencies. The Linux archive also includes a Dockerfile. The saved image served chat and reproduced one reference answer with WSL GPU passthrough. Native NVIDIA Container Toolkit setups remain unverified.

## Smaller GPUs

Full offload used 10,172 MiB of GPU weight buffers. Allow additional memory for working buffers, context, drivers and the desktop. For less VRAM, try `Run-Kestrel.cmd -GpuLayers 16` or append `--gpu-layers 16` on Linux. This reduced GPU weight buffers to **4,056 MiB** and reproduced one reference answer on each operating system. The remaining layers use system RAM. Lower the count further if necessary. Partial offload can be slower.

## What we measured

The portable runtime reads KZ22 directly. It expands the routing matrices in memory during loading, keeps the expert weights quantized and retrieves lookup rows on demand. It needs no reference model and writes no full GGUF. The original optimized [Windows 2.2 runtime](https://huggingface.co/jamescaden/Kestrel/resolve/main/Kestrel-Windows.zip?download=true) remains available.

| RTX 5090, full offload | Short tokens/s | Long tokens/s | Reference replies | Output hashes |
|---|---:|---:|---:|---:|
| Windows Fast | 264.0 | 291.2 | 12/12 | 24/24 |
| Windows Compact | 262.3 | 307.1 | 12/12 | 24/24 |
| Linux WSL2 Fast | 239.4 | 279.3 | 12/12 | 24/24 |
| Linux WSL2 Compact | 265.0 | 299.6 | 12/12 | 24/24 |

These are single developer runs from the final CUDA archives, with one slot, 4,096 context, speculative decoding and all 42 reported layers offloaded. Rates exclude prompt processing and the first token. Background work, storage and WSL overhead varied. Avoid ranking layouts or operating systems from these runs alone.

The reference set contained 11 correct answers and one mistake. All four runs reproduced that mistake. The separate 24 hashes compare fixed-length continuations. The earlier [2,070-question evaluation](https://huggingface.co/jamescaden/Kestrel/blob/main/BENCHMARKS.md) was performed during 2.2 development. It was not rerun for 2.3.

See [individual measurements](https://huggingface.co/jamescaden/Kestrel/blob/main/portable-results.json). To reproduce the speed test, run `python benchmark.py --model Fast --output run.json` from the extracted runtime with the local server idle. Substitute Compact if appropriate. [Share independent results or report problems](https://github.com/skidneydudz/Kestrel/issues/new?template=benchmark.md).

DudZ developed this derivative with AI assistance. The base is Qwen4-35B-A3B. Runtime components derive from llama.cpp b13007. See the licence and third-party notices included with each runtime. The compression encoder remains private.
