# ComfyUI-QwenVL Complete User Guide (v2.4.0)

**English** | [中文](USER_GUIDE_zh.md)

This guide covers all active nodes, parameters, model storage options, and recommended workflows in **ComfyUI-QwenVL**.

---

## Table of Contents

1. [Node Overview](#1-node-overview)
2. [QwenVL (HuggingFace / Transformers)](#2-qwenvl-huggingface--transformers)
3. [QwenVL (GGUF / llama.cpp)](#3-qwenvl-gguf--llamacpp)
4. [Prompt Enhancer Nodes (HF & GGUF)](#4-prompt-enhancer-nodes-hf--gguf)
5. [QwenVL HuggingFace Downloader](#5-qwenvl-huggingface-downloader)
6. [Multi-Image Batch, Video Scaling & Thinking Mode](#6-multi-image-batch-video-scaling--thinking-mode)
7. [Shared VRAM Memory & Multi-Node Workflows](#7-shared-vram-memory--multi-node-workflows)
8. [Custom Models & Multi-Drive Paths](#8-custom-models--multi-drive-paths)
9. [Standalone Python Engine & CLI](#9-standalone-python-engine--cli)
10. [Legacy Advanced Node Migration](#10-legacy-advanced-node-migration)

---

## 1. Node Overview

All nodes are located under the `🧪AILab/QwenVL` category:

| Display Name | Class Name | Backend | Purpose |
| :--- | :--- | :--- | :--- |
| **QwenVL** | `AILab_QwenVL` | Transformers (PyTorch) | Image, multi-image batch, and video understanding with FP16, FP8, and 4-bit/8-bit quantization. |
| **QwenVL (GGUF)** | `AILab_QwenVL_GGUF` | `llama-cpp-python` | Low-VRAM GGUF vision-language inference (requires matching `mmproj` projector for vision). |
| **QwenVL Prompt Enhancer** | `AILab_QwenVL_PromptEnhancer` | Transformers (PyTorch) | Text-only prompt rewriting, expansion, and structured prompt generation. |
| **QwenVL Prompt Enhancer (GGUF)** | `AILab_QwenVL_GGUF_PromptEnhancer` | `llama-cpp-python` | GGUF text prompt expansion with optional English translation output. |
| **QwenVL HuggingFace Downloader** | `AILab_HuggingFaceDownloader` | HuggingFace Hub / `hf-mirror` | Standalone model downloader with automatic `mmproj` discovery and `custom_models.json` registration. |

---

## 2. QwenVL (HuggingFace / Transformers)

`QwenVL` combines both everyday and advanced controls in a single node. Click the **Advanced** toggle button at the bottom of the node to expand fine-tuning parameters (the title changes to `QwenVL · Advanced` while expanded).

### Core Parameters (Always Visible)
- **`model_name`**: Selects a model from `hf_models.json` or `custom_models.json`. Models download automatically into `ComfyUI/models/LLM/hf/` on first use if not already present locally.
- **`quantization`**: `None (FP16)`, `8-bit (Balanced)`, or `4-bit (VRAM-friendly)`. Automatically ignored for pre-quantized FP8 models.
- **`attention_mode`**: `auto` (tries `sage` -> `flash_attention_2` -> `sdpa`), `sage`, `flash_attention_2`, or `sdpa`. Pre-quantized FP8 and BitsAndBytes 4-bit/8-bit models automatically use `sdpa` for stability.
- **`preset_prompt`**: Built-in task prompt from `system_prompts.json` (e.g., Detailed Description, Tags, Cinematic Description).
- **`custom_prompt`**: Overrides `preset_prompt` when non-empty.
- **`max_tokens`**: Maximum output length (`64`–`32768`, default `512`). Raise this when using reasoning / thinking models.
- **`keep_model_loaded`**: Keeps the model resident in VRAM after execution for fast sequential runs.
- **`seed`**: Controls reproducible sampling.

### Optional Sockets & Advanced Panel
- **`image`** (`IMAGE`): Accepts a single image or a multi-image batch (e.g., from ComfyUI's `Batch Images`).
- **`video`** (`IMAGE`): Accepts a video frame batch; automatically samples `frame_count` frames and scales resolution safely.
- **`device`**: `auto`, `cpu`, `mps`, or specific CUDA GPU (`cuda:0`, etc.).
- **`use_torch_compile`**: Enables `torch.compile` on CUDA for faster repeated runs (adds initial compile time).
- **`temperature`** (`0.1`–`1.0`, default `0.6`), **`top_p`** (`0.0`–`1.0`, default `0.9`), **`num_beams`** (`1`–`8`, default `1`), **`repetition_penalty`** (`0.5`–`2.0`, default `1.2`).
- **`frame_count`** (`1`–`64`, default `16`): Number of uniformly sampled frames from `video`.
- **`video_frame_size`**: `auto`, `384`, `448`, `512`, `768`, or `original`.
- **`custom_system_prompt`**: Optional system prompt prepended as the `system` role message.
- **`enable_thinking`** (default `False`): Enables thinking/reasoning mode on supported Qwen models.

---

## 3. QwenVL (GGUF / llama.cpp)

`QwenVL (GGUF)` runs quantized GGUF checkpoints via `llama-cpp-python` (see [LLAMA_CPP_PYTHON_VISION_INSTALL.md](LLAMA_CPP_PYTHON_VISION_INSTALL.md) for vision-enabled installation). Click **Advanced** at the bottom of the node to reveal `QwenVL (GGUF) · Advanced` controls.

### Core Parameters (Always Visible)
- **`model_name`**: Selects a model from `gguf_models.json` or `custom_models.json`.
- **`preset_prompt`** / **`custom_prompt`**: Task instruction (same behavior as `QwenVL`).
- **`max_tokens`**: `64`–`32768` (default `512`).
- **`keep_model_loaded`**: Keeps the GGUF model loaded between runs.
- **`seed`**: Reproducible generation seed.

### Optional Sockets & Advanced Panel
- **`image`** / **`video`**: Single image, multi-image batch, or video frame sequence.
- **`device`**: `auto`, `cpu`, `mps`, or specific CUDA GPU. CUDA runs automatically enable `flash_attn=True` when supported by your `llama-cpp-python` build to prevent vision-encoder OOM on large 27B models.
- **`temperature`**, **`top_p`**, **`repetition_penalty`**, **`top_k`**.
- **`frame_count`** & **`video_frame_size`**: Controls video frame sampling and dynamic resolution scaling.
- **`ctx`** (`1024`–`262144`, default `8192`): Context window size.
- **`n_batch`** (`64`–`32768`, default `512`): Prompt evaluation batch size.
- **`gpu_layers`** (`-1` = offload all layers to GPU, `0` = CPU only).
- **`image_max_tokens`** (`256`–`1024000`, default `4096`): Maximum vision token budget per image.
- **`pool_size`**: `llama.cpp` memory pool size.
- **`custom_system_prompt`**: Overrides the default assistant system prompt and preserves raw structured output (such as JSON).
- **`enable_thinking`** (default `False`): Allows reasoning models to emit `<think>` blocks instead of suppressing them.

---

## 4. Prompt Enhancer Nodes (HF & GGUF)

Both **QwenVL Prompt Enhancer** and **QwenVL Prompt Enhancer (GGUF)** take a short `prompt_text` and rewrite or expand it into a richer prompt (`ENHANCED_OUTPUT`).

- **Preset Mode** (leave `custom_system_prompt` blank): Uses your chosen style preset from `system_prompts.json` and automatically strips preambles, markdown fences, and `<think>` blocks so the output can connect directly to CLIP Text Encode.
- **Custom System Prompt Mode** (fill in `custom_system_prompt`): Respects your system prompt verbatim without appending anti-JSON or anti-`<think>` suffixes and preserves raw structured outputs (for example, JSON-output enhancers such as Qwen-Image-2.1).
- **`max_tokens`**: Supports up to `32768` tokens for reasoning-heavy enhancers.
- **`english_output`** (GGUF Enhancer): Optional second pass translating the enhanced prompt into clean English.

---

## 5. QwenVL HuggingFace Downloader

`AILab_HuggingFaceDownloader` is a standalone output node (`OUTPUT_NODE = True`) that runs without needing downstream connections and displays a color-coded status card directly on the node.

- **`repo_id`**: HuggingFace repository ID (e.g., `unsloth/Qwen3.8-27B-GGUF` or `Qwen/Qwen3-VL-8B-Instruct`).
- **`filename`**: Specific `.gguf` filename for single-file downloads, or leave blank to download a full Transformers repository.
- **`download_source`**: Switch between `HuggingFace (Official)` and `hf-mirror (China Mirror)` for faster downloads in restricted networks.
- **`save_folder`**: Leave on `auto` to route GGUF models to `ComfyUI/models/LLM/GGUF/<author>/<repo>/` and HF models to `ComfyUI/models/LLM/hf/<author>/<repo>/`.
- **`mmproj_filename`** (optional): Leave blank to auto-discover and download the matching `mmproj*.gguf` vision projector (prioritizing F16/BF16), or specify an exact projector filename.
- **`auto_add_to_custom_models`**: Automatically registers the downloaded model in `custom_models.json`. Refresh your browser (`F5` / `Ctrl+R`) afterward to see it in model dropdowns.

---

## 6. Multi-Image Batch, Video Scaling & Thinking Mode

- **Multi-Image Batch**: Connect ComfyUI's `Batch Images` node to `image` on either `QwenVL` or `QwenVL (GGUF)`. Every image in the batch is passed to the model in order for comparison, multi-reference analysis, or image-to-image prompt rewriting.
- **Adaptive Video Scaling**: When `video_frame_size` is set to `auto`, the node calculates a safe per-frame token budget from `ctx` and `frame_count`. Small/medium clips stay at native resolution; 1080p/4K clips are downscaled smoothly to prevent `failed to find a memory slot` and CUDA OOM errors.
- **Thinking Mode**: Expand **Advanced**, enable `enable_thinking`, and raise `max_tokens` (e.g., `4096`–`16384`) so chain-of-thought reasoning is not truncated.

---

## 7. Shared VRAM Memory & Multi-Node Workflows

Multiple `QwenVL` nodes (or multiple `QwenVL (GGUF)` nodes) in the same workflow automatically share a single loaded model in VRAM whenever their model and loading parameters match:

- Place 3 or 4 `QwenVL` nodes on the canvas (for example: Tags, Short Description, Detailed Description, Cinematic Prompt) using the same model.
- Set `keep_model_loaded = True` on the earlier nodes and `keep_model_loaded = False` on the final node.
- The model loads **once**, is reused across all nodes without duplicate VRAM usage or false quantization downgrades, and is cleanly unloaded after the final node completes.

---

## 8. Custom Models & Multi-Drive Paths

- **Custom Models**: See [custom_models.md](custom_models.md) for the unified 2-section `custom_models.json` format (`hf_models` and `gguf_models`).
- **Multi-Drive Loading**: Configure external model paths in ComfyUI's `extra_model_paths.yaml` (supports `LLM`, `llm`, and `gguf` keys case-insensitively). Existing local checkpoints are detected and loaded directly without triggering duplicate downloads.

---

## 9. Standalone Python Engine & CLI

External scripts and custom node packs can invoke QwenVL directly without ComfyUI UI boilerplate:

```python
from qwenvl_engine import is_qwenvl_available, run_qwenvl_vision, run_qwenvl_text
```

You can also run standalone command-line inference via `py/qwenvl_cli.py`:

```bash
python py/qwenvl_cli.py --help
```

---

## 10. Legacy Advanced Node Migration

In v2.4.0, `QwenVL (Advanced)` and `QwenVL Advanced (GGUF)` were merged into `QwenVL` and `QwenVL (GGUF)` behind the collapsible **Advanced** button.

Existing workflows referencing `AILab_QwenVL_Advanced` or `AILab_QwenVL_GGUF_Advanced` continue to run via a hidden legacy compatibility layer (`DEPRECATED = True`), but these legacy nodes will be permanently removed in 1–2 future releases. Please migrate saved workflows to `QwenVL` and `QwenVL (GGUF)` when convenient.
