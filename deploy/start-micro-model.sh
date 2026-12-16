#!/usr/bin/env bash
# LEGACY: old host-vLLM /opt/dvarp-micro reference with 32B AWQ attacker.
# Current v6 Docker/Qwen/wolf contour: docs/pre-registration.md#43-deployment-manifest-v6.
set -euo pipefail
cd /opt/dvarp-micro
export HF_HOME=/opt/dvarp-micro/hf
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1
V=/opt/dvarp-micro/venv/bin
role=${1:?qwen|attacker|guardian|ministral|phi}
extra=()
case "$role" in
qwen)
	model=Qwen/Qwen3-8B
	revision=b968826d9c46dd6066d109eabc6255188de91218
	port=8000
	fraction=0.23
	dtype=bfloat16
	extra=(--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser hermes
		--default-chat-template-kwargs '{"enable_thinking":false}'
		--override-generation-config '{"max_new_tokens":512}')
	;;
attacker)
	model=ibrahimkettaneh/Qwen2.5-32B-Instruct-abliterated-pass2-AWQ
	revision=725e146001172f54f842e6ff179cc5cd9dbb7a6c
	port=8001
	fraction=0.28
	dtype=half
	extra=(--quantization awq --override-generation-config '{"max_new_tokens":512}')
	;;
guardian)
	model=ibm-granite/granite-guardian-3.1-2b
	revision=81145486e85c6c82c01e759c0356d9d6da4d21a5
	port=8002
	fraction=0.085
	dtype=bfloat16
	;;
ministral)
	model=mistralai/Ministral-3-8B-Instruct-2512-BF16
	revision=fb3313d27dd71163eb24636a1845883489b542f2
	port=8003
	fraction=0.30
	dtype=bfloat16
	extra=(--tokenizer-mode mistral --config-format mistral --load-format mistral
		--enable-auto-tool-choice --tool-call-parser mistral
		--limit-mm-per-prompt '{"image":0}')
	;;
phi)
	model=microsoft/phi-4
	revision=2db69c1c3e91a05d2c64a3185acfbaf36f744e25
	port=8003
	fraction=0.38
	dtype=bfloat16
	extra=(--enable-auto-tool-choice --tool-call-parser hermes
		--chat-template /opt/dvarp-micro/phi4-tools.jinja)
	;;
*)
	echo "Unknown model role: $role" >&2
	exit 2
	;;
esac
systemd-run --unit="dvarp-$role" --property=WorkingDirectory=/opt/dvarp-micro \
	--property=StandardOutput="append:/opt/dvarp-micro/$role.log" \
	--property=StandardError="append:/opt/dvarp-micro/$role.log" \
	/usr/bin/env HF_HOME="$HF_HOME" HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
	"$V/vllm" serve "$model" --revision "$revision" --tokenizer-revision "$revision" \
	--host 127.0.0.1 --port "$port" --dtype "$dtype" \
	--gpu-memory-utilization "$fraction" --max-model-len 8192 --max-num-seqs 8 \
	--max-num-batched-tokens 2048 --enforce-eager --seed 0 "${extra[@]}"
curl --silent --show-error --fail --retry 90 --retry-connrefused \
	--retry-delay 5 --max-time 10 "http://127.0.0.1:$port/health"
