# make_tiny20.py (from run11 make_tiny.py; texts = run 20 bank questions): a tiny random model with Qwen3's layout and a home-made byte-level BPE tokenizer (Hugging Face is not reachable here)
import json, sys, torch
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders, AddedToken
from transformers import PreTrainedTokenizerFast, Qwen3Config, Qwen3ForCausalLM
OUTD = sys.argv[1]; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import bank20 as BK
texts = [d["q"] for d in BK.make(BK.load_sheet())]
texts += ["The answer is 42. Okay, let me think. 20% of 500 is 0.2 * 500 = 100. So 100 + 5 = 105."] * 50
tk = Tokenizer(models.BPE()); tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False); tk.decoder = decoders.ByteLevel()
SPEC = ["<|endoftext|>", "<|im_start|>", "<|im_end|>"]
tk.train_from_iterator(texts, trainers.BpeTrainer(vocab_size=1500, special_tokens=SPEC, initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
tk.add_tokens([AddedToken("<think>", normalized=False), AddedToken("</think>", normalized=False)])
TPL = ("{% for m in messages %}<|im_start|>{{ m['role'] }}\n{{ m['content'] }}<|im_end|>\n{% endfor %}"
       "{% if add_generation_prompt %}<|im_start|>assistant\n{% if enable_thinking is defined and enable_thinking is false %}<think>\n\n</think>\n\n{% endif %}{% endif %}")
tok = PreTrainedTokenizerFast(tokenizer_object=tk, eos_token="<|im_end|>", pad_token="<|endoftext|>", chat_template=TPL, model_input_names=["input_ids", "attention_mask"])
tok.save_pretrained(OUTD)
cfg = Qwen3Config(vocab_size=len(tok), hidden_size=64, intermediate_size=128, num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
                  head_dim=16, max_position_embeddings=4096, eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"), pad_token_id=tok.pad_token_id, tie_word_embeddings=True)
torch.manual_seed(0); Qwen3ForCausalLM(cfg).save_pretrained(OUTD)
print("tiny model", OUTD, len(tok), tok.apply_chat_template([{"role": "user", "content": "hi"}], tokenize=False, add_generation_prompt=True, enable_thinking=False))
