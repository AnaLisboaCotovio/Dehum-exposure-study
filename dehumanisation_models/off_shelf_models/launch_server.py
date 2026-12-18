from sglang.test.doc_patch import launch_server_cmd
from sglang.utils import wait_for_server

# This is equivalent to running the following command in your terminal
# python3 -m sglang.launch_server --model-path qwen/qwen2.5-0.5b-instruct --host 0.0.0.0

server_process, port = launch_server_cmd(
    """
    python3 -m sglang.launch_server \
    --model-path openai/gpt-oss-120b \
    --host 0.0.0.0 \
    --mem-fraction-static 0.8 \
    --reasoning-parser gpt-oss \
    --log-level warning
    """
)

wait_for_server(f"http://localhost:{port}")

# python3 -m sglang.launch_server --model-path qwen/qwen2.5-0.5b-instruct --host 0.0.0.0 --mem-fraction-static 0.6 --log-level warning