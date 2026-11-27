Single local bench run of Unsloth Inkling-2-Mini-UD-Q4_K_M till the end of 256K context.

```
llama-server-inkling \
  --model ~/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_M.gguf \
  --mmproj ~/models/inkling-2-mini/mmproj-F16.gguf \
  --no-mmproj-offload \
  --alias inkling-2-mini \
  --jinja \
  --n-gpu-layers 99 \
  --cpu-moe \
  --moe-cache-mib 2048 \
  --moe-cache-cpu-share 0.45 \
  --load-mode mmap+mlock \
  --ubatch-size 1024 \
  --ctx-size 262144 \
  --cache-type-k q4_0 \
  --cache-type-v q4_0 \
  --flash-attn on \
  --parallel 1 \
  --temp 1.0 \
  --top-p 1.0 \
  --top-k 0 \
  --min-p 0.0 \
  --host 127.0.0.1 \
  --port 8089
```

The prompt:

>Your main task is a benchmark -- you are being run on a local machine and I want to see that AI works all the way to the context cap.
>
>So you need to do some stuff endlessly - don't stop. Not stopping is the main precondion. Go on forever.
>
>Just so your work would produce something interesting, do some python web app and make some small games there. A single portal, from main you select a game, and play that minigame. So you just add minigames endlessly with different fun aspects
