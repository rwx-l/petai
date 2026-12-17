# Optional local sentence search

The [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
compares new questions with earlier answers in the same project. Tailor
uses local ONNX inference. The helper receives text on stdin, loads
files from a separate private environment and returns normalised vectors
on stdout. It has no network step at inference time. The selected
exchanges can still reach your authorised Codex reviewer.

From `agent-kit/`, on Linux with uv, curl and sha256sum, use a fresh
directory for the one-time download. Run the following in a subshell.

```sh
(
set -eu
umask 077
dir="$HOME/.local/share/tailor/encoder"
test ! -e "$dir"
uv venv --python 3.13 "$dir"
uv pip install --python "$dir/bin/python" --only-binary :all: \
    tokenizers==0.22.2 numpy==2.5.5 onnxruntime==1.32.0
source_url=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
curl --proto '=https' --proto-redir '=https' -fsSL --max-time 120 \
    "$source_url/onnx/model.onnx" -o "$dir/model.onnx"
curl --proto '=https' --proto-redir '=https' -fsSL --max-time 50 \
    "$source_url/tokenizer.json" -o "$dir/tokenizer.json"
echo "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452  $dir/model.onnx" | sha256sum --check
echo "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037  $dir/tokenizer.json" | sha256sum --check
install -m 600 integrations/encoder/encode.py "$dir/encode.py"
uv run python tests/cases/cli.py
)
```

The last command tests ranking on synthetic data without contacting a
reviewer. Check the result after installation. `tailor auto status` reports
the presence of the local helper. If the helper fails, retrieval can
still use words in common. Renaming `encode.py` disables future local
encoding. The private archive retains existing vectors until their chats
are forgotten. Use a new cache table if changing the encoder model.
