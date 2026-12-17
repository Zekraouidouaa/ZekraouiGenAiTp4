"""Local Streamlit interface for the GRPO-trained MBPP code model."""
import os
import re

import streamlit as st
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = os.getenv("MODEL_ID", "DouaaZekraoui/qwen2.5-0.5b-mbpp-grpo")
SYSTEM_PROMPT = "You are an expert Python programmer. Reply with only the Python code in a single ```python block."


@st.cache_resource(show_spinner="Loading the trained model locally…")
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype="auto", device_map="auto")
    model.eval()
    return tokenizer, model


def clean_completion(text: str) -> str:
    match = re.search(r"```(?:python|py)?\s*\n?(.*?)```", text, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else text.strip()


st.set_page_config(page_title="MBPP Code Assistant", page_icon="🐍")
st.title("MBPP Code Assistant")
st.caption(f"Local inference with the GRPO-trained model `{MODEL_ID}`")
st.write("Describe a Python function and the model will generate an implementation.")
task = st.text_area("Function description", placeholder="Write a function that returns the largest number in a list.", height=120)
max_tokens = st.slider("Maximum new tokens", min_value=64, max_value=512, value=256, step=32)

if st.button("Generate code", type="primary", disabled=not task.strip()):
    tokenizer, model = load_model()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task.strip()},
    ]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with st.spinner("Generating…"):
        with torch.inference_mode():
            output = model.generate(**inputs, max_new_tokens=max_tokens, do_sample=False,
                                    pad_token_id=tokenizer.pad_token_id)
    answer = tokenizer.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    st.subheader("Generated Python")
    st.code(clean_completion(answer), language="python")
    st.caption("Review and test generated code before using it.")

with st.expander("Model and privacy"):
    st.write("The app downloads the public model files from Hugging Face on first use and runs generation in this Python process. The prompt is not sent to a hosted inference API.")
