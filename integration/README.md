# DudZ Kestrel Hub integration

Use this Python client to download **one** supported model from Hugging Face, check its byte count and SHA-256, and optionally start its local runtime. Choose an entry from the table. The two families use different decoders.

| Client choice | File in the Hub repository | Model GB | Published native runtime |
|---|---|---:|---|
| `OsmiumQuick` | [Kestrel-Quick.dosm](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) | 2.318 | Windows x64 NVIDIA, Quick profile |
| `OsmiumCompact` | [Kestrel-Compact.dosm](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) | 2.305 | Windows x64 NVIDIA, Combined profile |
| `Fast` | [DudZ-Kestrel-Fast.kz](https://huggingface.co/jamescaden/Kestrel) | 13.673 | Windows or Linux x64 NVIDIA, Kestrel 2.3 |
| `Compact` | [DudZ-Kestrel-Compact.kz](https://huggingface.co/jamescaden/Kestrel) | 13.227 | Windows or Linux x64 NVIDIA, Kestrel 2.3 |

Sizes are decimal and exclude runtimes. The 1.5B Osmium release is a separate DeepSeek and Qwen blend. The larger Kestrel release derives from Qwen4. Neither family requires its original checkpoint for chat. See [file identification](FORMAT.md) and [developer measurements](EVIDENCE.md).

## Get started

Use Python 3.11 or newer, this directory from [the Kestrel repository](https://github.com/skidneydudz/Kestrel/tree/main/integration), and a local filesystem supporting hard links. The client uses the standard library. The native runtimes require the GPU, driver and operating system listed on the corresponding model card. The Osmium build was tested on an RTX 5090. No Hub token or administrator privileges are normally needed.

Run commands from this integration directory. The following Windows example downloads Quick and its matching runtime archive. Omit `--download-runtime` to fetch only the model on any platform.

~~~powershell
python dudz_kestrel.py OsmiumQuick --models ./models --download --download-runtime
~~~

The client checks both files against the published sizes and digests. An interrupted transfer requires restarting. Existing files are checked and never overwritten. Before extracting executable content, follow the [Osmium release verification instructions](https://huggingface.co/jamescaden/Kestrel-Osmium-1.5B) for the detached signature, manifest and project certificate. Extract the verified archive into an empty trusted location. Pass the actual folder containing `run.py`.

~~~powershell
python dudz_kestrel.py OsmiumQuick --models ./models --runtime ./Kestrel-Osmium-Windows-x64 --check-only
python dudz_kestrel.py OsmiumQuick --models ./models --runtime ./Kestrel-Osmium-Windows-x64
~~~

Open [local chat](http://127.0.0.1:8080). Keep it on loopback and press Ctrl+C to stop. Use `--port 8090` for a different port. First launch can fetch pinned CUDA dependencies. Follow the release's offline instructions if the machine is disconnected. The client hashes the full model before invoking the native launcher, adding startup time to published runtime measurements.

## Larger Kestrel 2.3

Use `Fast` or `Compact` and follow the [2.3 signature and setup guide](https://huggingface.co/jamescaden/Kestrel/blob/main/PORTABLE.md). Extract the verified archive. Pass the folder containing `Start-Kestrel.ps1` on Windows or `run.py` on Linux.

~~~sh
python3 dudz_kestrel.py Fast --models ./models --download --download-runtime
python3 dudz_kestrel.py Fast --models ./models --runtime ./Kestrel-Linux-x64-cuda-13.5 --check-only
python3 dudz_kestrel.py Fast --models ./models --runtime ./Kestrel-Linux-x64-cuda-13.5
~~~

On Windows, use `python` and `./Kestrel-Windows-x64-cuda-13.5`. The client invokes the KZ PowerShell launcher with a process-local RemoteSigned policy. Respect device policy if scripts are blocked. The 2.3 setup may download CUDA libraries even for a runtime check.

## Python API

~~~python
from dudz_kestrel import load_from_hub

path = load_from_hub("OsmiumCompact", "./models", download=True)
print(path)
~~~

Omit `download=True` to require an existing model. The function returns a verified local path and never starts inference. The CLI launches only with an explicit `--runtime`. It checks the launcher script against a fixed digest. Use a trusted extracted directory because other files there can also execute.

Run `python -B test_client.py` for offline tests. Only the four named files are supported. The client does not execute code from model metadata. Native decoders are supplied as binaries. The encoder is private. The integration code follows the repository's Apache-2.0 licence. Each model, runtime and dependency retains its own terms.
