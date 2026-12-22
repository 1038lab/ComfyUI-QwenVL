import torch

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

try:
    from AILab_QwenVL import (
        ATTENTION_MODES,
        HF_VL_MODELS,
        PRESET_PROMPTS as HF_PRESET_PROMPTS,
        Quantization,
        QwenVLBase,
        TOOLTIPS,
        load_model_configs,
    )

    class AILab_QwenVL_Advanced(QwenVLBase):
        DEPRECATED = True

        @classmethod
        def VALIDATE_INPUTS(cls, **kwargs):
            return True

        @classmethod
        def INPUT_TYPES(cls):
            load_model_configs()
            models = list(HF_VL_MODELS.keys())
            default_model = models[0] if models else "Qwen3-VL-4B-Instruct"
            prompts = HF_PRESET_PROMPTS or ["Describe this image in detail."]
            preferred_prompt = "🖼️ Detailed Description"
            default_prompt = preferred_prompt if preferred_prompt in prompts else prompts[0]

            num_gpus = torch.cuda.device_count()
            gpu_list = [f"cuda:{i}" for i in range(num_gpus)]
            device_options = ["auto", "cpu", "mps"] + gpu_list

            return {
                "required": {
                    "model_name": (models, {"default": default_model, "tooltip": TOOLTIPS["model_name"]}),
                    "quantization": (Quantization.get_values(), {"default": Quantization.FP16.value, "tooltip": TOOLTIPS["quantization"]}),
                    "attention_mode": (ATTENTION_MODES, {"default": "auto", "tooltip": TOOLTIPS["attention_mode"]}),
                    "use_torch_compile": ("BOOLEAN", {"default": False, "tooltip": TOOLTIPS["use_torch_compile"]}),
                    "device": (device_options, {"default": "auto", "tooltip": TOOLTIPS["device"]}),
                    "preset_prompt": (prompts, {"default": default_prompt, "tooltip": TOOLTIPS["preset_prompt"]}),
                    "custom_prompt": ("STRING", {"default": "", "multiline": True, "tooltip": TOOLTIPS["custom_prompt"]}),
                    "max_tokens": ("INT", {"default": 512, "min": 64, "max": 32768, "tooltip": TOOLTIPS["max_tokens"]}),
                    "temperature": ("FLOAT", {"default": 0.6, "min": 0.1, "max": 1.0, "tooltip": TOOLTIPS["temperature"]}),
                    "top_p": ("FLOAT", {"default": 0.9, "min": 0.0, "max": 1.0, "tooltip": TOOLTIPS["top_p"]}),
                    "num_beams": ("INT", {"default": 1, "min": 1, "max": 8, "tooltip": TOOLTIPS["num_beams"]}),
                    "repetition_penalty": ("FLOAT", {"default": 1.2, "min": 0.5, "max": 2.0, "tooltip": TOOLTIPS["repetition_penalty"]}),
                    "frame_count": ("INT", {"default": 16, "min": 1, "max": 64, "tooltip": TOOLTIPS["frame_count"]}),
                    "video_frame_size": (["auto", "384", "448", "512", "768", "original"], {"default": "auto", "tooltip": TOOLTIPS["video_frame_size"]}),
                    "keep_model_loaded": ("BOOLEAN", {"default": True, "tooltip": TOOLTIPS["keep_model_loaded"]}),
                    "seed": ("INT", {"default": 1, "min": 1, "max": 2**32 - 1, "tooltip": TOOLTIPS["seed"]}),
                },
                "optional": {
                    "image": ("IMAGE",),
                    "video": ("IMAGE",),
                    "custom_system_prompt": ("STRING", {"default": "", "multiline": True, "tooltip": "Optional system prompt prepended to the conversation."}),
                    "enable_thinking": ("BOOLEAN", {"default": False, "tooltip": "Enable thinking/reasoning mode on supported Qwen models."}),
                },
            }

        RETURN_TYPES = ("STRING",)
        RETURN_NAMES = ("RESPONSE",)
        FUNCTION = "process"
        CATEGORY = "🧪AILab/QwenVL"

        def process(self, model_name, quantization, attention_mode, use_torch_compile, device, preset_prompt, custom_prompt, max_tokens, temperature, top_p, num_beams, repetition_penalty, frame_count, video_frame_size, keep_model_loaded, seed, image=None, video=None, custom_system_prompt="", enable_thinking=False):
            return self.run(model_name, quantization, preset_prompt, custom_prompt, image, video, frame_count, max_tokens, temperature, top_p, num_beams, repetition_penalty, seed, keep_model_loaded, attention_mode, use_torch_compile, device, video_frame_size=video_frame_size, custom_system_prompt=custom_system_prompt, enable_thinking=enable_thinking)

    NODE_CLASS_MAPPINGS["AILab_QwenVL_Advanced"] = AILab_QwenVL_Advanced
    NODE_DISPLAY_NAME_MAPPINGS["AILab_QwenVL_Advanced"] = "QwenVL (Advanced)"
except Exception:
    pass

try:
    from AILab_QwenVL_GGUF import (
        PRESET_PROMPTS as GGUF_PRESET_PROMPTS,
        QwenVLGGUFBase,
        _load_gguf_vl_catalog,
    )

    class AILab_QwenVL_GGUF_Advanced(QwenVLGGUFBase):
        DEPRECATED = True

        @classmethod
        def VALIDATE_INPUTS(cls, **kwargs):
            return True

        @classmethod
        def INPUT_TYPES(cls):
            catalog = _load_gguf_vl_catalog()
            all_models = catalog.get("models") or {}
            model_keys = sorted(list(all_models.keys())) or ["(edit gguf_models.json)"]
            default_model = model_keys[0]

            prompts = GGUF_PRESET_PROMPTS or ["🖼️ Detailed Description"]
            preferred_prompt = "🖼️ Detailed Description"
            default_prompt = preferred_prompt if preferred_prompt in prompts else prompts[0]

            num_gpus = torch.cuda.device_count()
            gpu_list = [f"cuda:{i}" for i in range(num_gpus)]
            device_options = ["auto", "cpu", "mps"] + gpu_list

            return {
                "required": {
                    "model_name": (model_keys, {"default": default_model}),
                    "device": (device_options, {"default": "auto"}),
                    "preset_prompt": (prompts, {"default": default_prompt}),
                    "custom_prompt": ("STRING", {"default": "", "multiline": True}),
                    "max_tokens": ("INT", {"default": 512, "min": 64, "max": 32768}),
                    "temperature": ("FLOAT", {"default": 0.6, "min": 0.0, "max": 2.0}),
                    "top_p": ("FLOAT", {"default": 0.9, "min": 0.0, "max": 1.0}),
                    "repetition_penalty": ("FLOAT", {"default": 1.2, "min": 0.5, "max": 2.0}),
                    "frame_count": ("INT", {"default": 16, "min": 1, "max": 64}),
                    "video_frame_size": (["auto", "384", "448", "512", "768", "original"], {"default": "auto"}),
                    "ctx": ("INT", {"default": 8192, "min": 1024, "max": 262144, "step": 512}),
                    "n_batch": ("INT", {"default": 512, "min": 64, "max": 32768, "step": 64}),
                    "gpu_layers": ("INT", {"default": -1, "min": -1, "max": 200}),
                    "image_max_tokens": ("INT", {"default": 4096, "min": 256, "max": 1024000, "step": 256}),
                    "top_k": ("INT", {"default": 0, "min": 0, "max": 32768}),
                    "pool_size": ("INT", {"default": 4194304, "min": 1048576, "max": 10485760, "step": 524288}),
                    "keep_model_loaded": ("BOOLEAN", {"default": True}),
                    "seed": ("INT", {"default": 1, "min": 1, "max": 2**32 - 1}),
                },
                "optional": {
                    "image": ("IMAGE",),
                    "video": ("IMAGE",),
                    "custom_system_prompt": ("STRING", {"default": "", "multiline": True, "tooltip": "Optional system prompt overriding the default assistant instruction."}),
                    "enable_thinking": ("BOOLEAN", {"default": False, "tooltip": "Enable thinking/reasoning mode on supported Qwen models."}),
                },
            }

        RETURN_TYPES = ("STRING",)
        RETURN_NAMES = ("RESPONSE",)
        FUNCTION = "process"
        CATEGORY = "🧪AILab/QwenVL"

        def process(
            self,
            model_name,
            device,
            preset_prompt,
            custom_prompt,
            max_tokens,
            temperature,
            top_p,
            repetition_penalty,
            frame_count,
            video_frame_size,
            ctx,
            n_batch,
            gpu_layers,
            image_max_tokens,
            top_k,
            pool_size,
            keep_model_loaded,
            seed,
            image=None,
            video=None,
            custom_system_prompt="",
            enable_thinking=False,
        ):
            return self.run(
                model_name=model_name,
                preset_prompt=preset_prompt,
                custom_prompt=custom_prompt,
                image=image,
                video=video,
                frame_count=frame_count,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                repetition_penalty=repetition_penalty,
                seed=seed,
                keep_model_loaded=keep_model_loaded,
                device=device,
                ctx=ctx,
                n_batch=n_batch,
                gpu_layers=gpu_layers,
                image_max_tokens=image_max_tokens,
                top_k=top_k,
                pool_size=pool_size,
                video_frame_size=video_frame_size,
                custom_system_prompt=custom_system_prompt,
                enable_thinking=enable_thinking,
            )

    NODE_CLASS_MAPPINGS["AILab_QwenVL_GGUF_Advanced"] = AILab_QwenVL_GGUF_Advanced
    NODE_DISPLAY_NAME_MAPPINGS["AILab_QwenVL_GGUF_Advanced"] = "QwenVL Advanced (GGUF)"
except Exception:
    pass
