# ComfyUI-QwenVL 完整使用指南（v2.4.0）

[English](USER_GUIDE.md) | **中文**

本指南全面介绍 **ComfyUI-QwenVL** 当前所有正式节点、参数说明、模型路径配置与最佳实践工作流。

---

## 目录

1. [节点总览](#1-节点总览)
2. [QwenVL（HuggingFace / Transformers 后端）](#2-qwenvlhuggingface--transformers-后端)
3. [QwenVL (GGUF)（llama.cpp 后端）](#3-qwenvl-ggufllamacpp-后端)
4. [提示词增强器节点（HF & GGUF）](#4-提示词增强器节点hf--gguf)
5. [QwenVL HuggingFace 模型下载器](#5-qwenvl-huggingface-模型下载器)
6. [多图 Batch、视频自适应缩放与 Thinking 模式](#6-多图-batch视频自适应缩放与-thinking-模式)
7. [多节点自动共享显存工作流](#7-多节点自动共享显存工作流)
8. [自定义模型与多盘路径配置](#8-自定义模型与多盘路径配置)
9. [独立 Python 引擎与命令行 CLI](#9-独立-python-引擎与命令行-cli)
10. [旧版 Advanced 节点迁移说明](#10-旧版-advanced-节点迁移说明)

---

## 1. 节点总览

所有节点均位于 `🧪AILab/QwenVL` 分类下：

| 节点显示名称 | 类名 | 推理后端 | 主要用途 |
| :--- | :--- | :--- | :--- |
| **QwenVL** | `AILab_QwenVL` | Transformers (PyTorch) | 单图、多图批量与视频理解，支持 FP16、FP8 及 4-bit / 8-bit 即时量化。 |
| **QwenVL (GGUF)** | `AILab_QwenVL_GGUF` | `llama-cpp-python` | 低显存 GGUF 视觉语言推理（识图需配套 `mmproj` 视觉投影文件）。 |
| **QwenVL Prompt Enhancer** | `AILab_QwenVL_PromptEnhancer` | Transformers (PyTorch) | 纯文本提示词润色、扩写与结构化提示词生成。 |
| **QwenVL Prompt Enhancer (GGUF)** | `AILab_QwenVL_GGUF_PromptEnhancer` | `llama-cpp-python` | GGUF 纯文本提示词增强，支持强制输出英文。 |
| **QwenVL HuggingFace Downloader** | `AILab_HuggingFaceDownloader` | HuggingFace / `hf-mirror` | 独立模型下载节点，自动匹配 `mmproj` 并可一键写入 `custom_models.json`。 |

---

## 2. QwenVL（HuggingFace / Transformers 后端）

`QwenVL` 将常用参数与高级参数合二为一：默认保持精简界面，点击节点底部的 **Advanced** 按钮即可展开全部高级选项（展开时标题自动显示为 `QwenVL · Advanced`）。

### 核心参数（默认可见）
- **`model_name`**：从 `hf_models.json` 或 `custom_models.json` 选择模型；本地不存在时首次运行会自动下载至 `ComfyUI/models/LLM/hf/`。
- **`quantization`**：`None (FP16)`、`8-bit (Balanced)`、`4-bit (VRAM-friendly)`；预量化 FP8 模型会自动忽略此项。
- **`attention_mode`**：`auto`（依次尝试 `sage` -> `flash_attention_2` -> `sdpa`）、`sage`、`flash_attention_2` 或 `sdpa`。FP8 与 BitsAndBytes 量化模型会自动回退至 `sdpa` 以保证稳定。
- **`preset_prompt`**：内置任务提示词预设（来自 `system_prompts.json`）。
- **`custom_prompt`**：自定义提示词，填写后覆盖 `preset_prompt`。
- **`max_tokens`**：最大生成词元数（`64`–`32768`，默认 `512`）。开启 Thinking 模式时建议适当调高。
- **`keep_model_loaded`**：运行结束后将模型保留在显存中，加速连续运行。
- **`seed`**：随机种子，确保结果可复现。

### 可选端口与 Advanced 展开参数
- **`image`**（`IMAGE`）：支持单张图片或批量多图（如连接 ComfyUI 原生 `Batch Images`）。
- **`video`**（`IMAGE`）：输入视频帧序列，自动按 `frame_count` 均匀抽帧并自适应缩放分辨率。
- **`device`**：`auto`、`cpu`、`mps` 或指定 CUDA 显卡（如 `cuda:0`）。
- **`use_torch_compile`**：在 CUDA 上启用 `torch.compile` 加速（首次编译需要额外耗时）。
- **`temperature`**（`0.1`–`1.0`）、**`top_p`**（`0.0`–`1.0`）、**`num_beams`**（`1`–`8`）、**`repetition_penalty`**（`0.5`–`2.0`）。
- **`frame_count`**（`1`–`64`，默认 `16`）：视频抽帧数量。
- **`video_frame_size`**：`auto`、`384`、`448`、`512`、`768` 或 `original`。
- **`custom_system_prompt`**：可选自定义系统提示词，作为独立 `system` 角色插入对话。
- **`enable_thinking`**（默认 `False`）：在支持的 Qwen 推理模型上开启思考模式。

---

## 3. QwenVL (GGUF)（llama.cpp 后端）

`QwenVL (GGUF)` 通过 `llama-cpp-python` 运行 GGUF 量化模型（视觉支持安装指南见 [LLAMA_CPP_PYTHON_VISION_INSTALL.md](LLAMA_CPP_PYTHON_VISION_INSTALL.md)）。点击底部 **Advanced** 按钮展开 `QwenVL (GGUF) · Advanced` 高级参数。

### 核心参数（默认可见）
- **`model_name`**：从 `gguf_models.json` 或 `custom_models.json` 选择模型。
- **`preset_prompt`** / **`custom_prompt`**：预设或自定义任务提示词。
- **`max_tokens`**：`64`–`32768`（默认 `512`）。
- **`keep_model_loaded`**：是否在显存中保留模型。
- **`seed`**：随机种子。

### 可选端口与 Advanced 展开参数
- **`image`** / **`video`**：支持单图、多图 Batch 或视频帧序列。
- **`device`**：`auto`、`cpu`、`mps` 或指定 CUDA 显卡。CUDA 环境下会自动启用 `flash_attn=True`（前提是已安装的 `llama-cpp-python` 支持），大幅降低 27B 等大尺寸模型视觉编码器显存占用。
- **`temperature`**、**`top_p`**、**`repetition_penalty`**、**`top_k`**。
- **`frame_count`** 与 **`video_frame_size`**：控制视频抽帧数与分辨率缩放。
- **`ctx`**（`1024`–`262144`，默认 `8192`）：上下文窗口长度。
- **`n_batch`**（`64`–`32768`，默认 `512`）：批处理大小。
- **`gpu_layers`**：卸载至 GPU 的层数（`-1` 为全部卸载，`0` 为纯 CPU）。
- **`image_max_tokens`**（`256`–`1024000`，默认 `4096`）：单图视觉 token 预算上限。
- **`pool_size`**：`llama.cpp` 内存池大小。
- **`custom_system_prompt`**：覆盖默认系统提示词，并保留 JSON 等原始结构化输出。
- **`enable_thinking`**（默认 `False`）：允许推理模型输出 `<think>` 思考过程。

---

## 4. 提示词增强器节点（HF & GGUF）

**QwenVL Prompt Enhancer** 与 **QwenVL Prompt Enhancer (GGUF)** 用于将简短的 `prompt_text` 扩写为更丰富的提示词（输出 `ENHANCED_OUTPUT`）：

- **预设模式**（`custom_system_prompt` 留空）：按所选风格自动扩写，并清理多余前缀、代码块与 `<think>` 标签，可直接接入 CLIP 文本编码器。
- **自定义 System Prompt 模式**（填写 `custom_system_prompt`）：严格按你的系统指令执行，不再附加禁 JSON / 禁 `<think>` 后缀，也不强制剥离原始结构（适用于 Qwen-Image-2.1 等要求输出 JSON 的增强模型）。
- **`max_tokens`**：支持最高 `32768`，避免长思考被截断。
- **`english_output`**（GGUF 版专属）：可选自动二次翻译为地道英文提示词。

---

## 5. QwenVL HuggingFace 模型下载器

`AILab_HuggingFaceDownloader` 是独立输出节点（`OUTPUT_NODE = True`），无需连接下游节点即可运行，并在节点内直接渲染彩色状态卡片：

- **`repo_id`**：HuggingFace 仓库地址（如 `unsloth/Qwen3.8-27B-GGUF` 或 `Qwen/Qwen3-VL-8B-Instruct`）。
- **`filename`**：GGUF 单文件名称；下载完整 Transformers 仓库时留空即可。
- **`download_source`**：一键切换 `HuggingFace (Official)` 或 `hf-mirror (China Mirror)` 国内镜像加速。
- **`save_folder`**：默认 `auto`，自动将 GGUF 模型存入 `ComfyUI/models/LLM/GGUF/<作者>/<仓库>/`，将 HF 模型存入 `ComfyUI/models/LLM/hf/<作者>/<仓库>/`。
- **`mmproj_filename`**（可选）：留空时自动在仓库中发现并下载配套的 `mmproj*.gguf` 视觉投影文件（优先 F16/BF16），也可手动指定文件名。
- **`auto_add_to_custom_models`**：下载完成后自动写入 `custom_models.json`。完成后按 `F5` / `Ctrl+R` 刷新浏览器即可在下拉列表中选择新模型。

---

## 6. 多图 Batch、视频自适应缩放与 Thinking 模式

- **多图 Batch**：通过 ComfyUI 原生 `Batch Images` 将多张图片拼成 batch 接入 `QwenVL` 或 `QwenVL (GGUF)` 的 `image` 端口，节点会按顺序将所有图片完整传入模型，支持多图对比与多参考图提示词改写。
- **视频自适应缩放**：`video_frame_size = auto` 时，节点会根据 `ctx` 与 `frame_count` 自动计算安全单帧预算；中小分辨率视频保持原画质，1080p/4K 视频自动等比缩放，避免 `failed to find a memory slot` 与 CUDA OOM。
- **Thinking 模式**：展开 **Advanced**，开启 `enable_thinking`，并将 `max_tokens` 调高至 `4096`–`16384`。

---

## 7. 多节点自动共享显存工作流

同一工作流中放置多个 `QwenVL`（或 `QwenVL (GGUF)`）节点时，只要模型与加载参数一致，所有节点会**自动共享显存中同一份已加载模型**：

- 例如对同一张图同时生成 Tags、简述、详述、电影感提示词：在画布上放置 4 个 `QwenVL` 节点，前 3 个开启 `keep_model_loaded = True`，最后一个设为 `keep_model_loaded = False`。
- 全程模型**只加载 1 次**、不重复占显存、不触发误降级，最后一个节点跑完自动释放显存。

---

## 8. 自定义模型与多盘路径配置

- **自定义模型配置**：详见 [custom_models.md](custom_models.md)（统一为 `hf_models` 与 `gguf_models` 两段式配置）。
- **外置盘 / 跨盘加载**：支持 ComfyUI 标准的 `extra_model_paths.yaml`（不区分大小写识别 `LLM`、`llm`、`gguf` 目录），本地已有模型直接加载，不重复联网下载。

---

## 9. 独立 Python 引擎与命令行 CLI

外部脚本或其他 ComfyUI 插件可直接调用共享推理引擎：

```python
from qwenvl_engine import is_qwenvl_available, run_qwenvl_vision, run_qwenvl_text
```

也可在终端通过 `py/qwenvl_cli.py` 直接执行推理：

```bash
python py/qwenvl_cli.py --help
```

---

## 10. 旧版 Advanced 节点迁移说明

从 v2.4.0 起，`QwenVL (Advanced)` 与 `QwenVL Advanced (GGUF)` 已合并进 `QwenVL` 与 `QwenVL (GGUF)` 的底部 **Advanced** 折叠面板。

旧工作流中的 `AILab_QwenVL_Advanced` 和 `AILab_QwenVL_GGUF_Advanced` 目前通过隐藏的 Legacy 兼容层（`DEPRECATED = True`）保持正常运行，但将在未来 1–2 个版本后正式删除，请老用户尽快将工作流迁移至合并后的 `QwenVL` / `QwenVL (GGUF)` 节点。
