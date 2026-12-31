import os
import sys
import subprocess
import requests

API_KEY = os.getenv("GROQ_API_KEY")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "qwen/qwen3.8-27b"

SYSTEM_PROMPT = """You are an autonomous senior engineer that patches code with ZERO breakage.
NEVER rewrite whole files. Output patches using EXACTLY this format:

<<<<<<< SEARCH
exact text to find
=======
exact replacement text
>>>>>>> REPLACE

Always preserve existing indentation and logic. Only change what is strictly necessary.
"""

def call_ai(user_prompt, target_file_content):
    prompt = f"User Request: {user_prompt}\n\nCurrent file content:\n--- START ---\n{target_file_content}\n--- END ---"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }
    res = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    res.raise_for_status()
    return res.json()["choices"][0]["message"]["content"]

def apply_patch(content, patch_text):
    if "<<<<<<< SEARCH" not in patch_text or "=======" not in patch_text or ">>>>>>> REPLACE" not in patch_text:
        return None, "Error: AI did not use SEARCH/REPLACE format."
    
    parts = patch_text.split("<<<<<<< SEARCH")[1].split(">>>>>>> REPLACE")[0]
    search_block, replace_block = parts.split("=======")
    search_block = search_block.strip("\r\n")
    replace_block = replace_block.strip("\r\n")
    
    if search_block not in content:
        return None, "Error: SEARCH block not found in file."
    
    new_content = content.replace(search_block, replace_block, 1)
    return new_content, None

def test_code(filename):
    res = subprocess.run([sys.executable, "-m", "py_compile", filename], capture_output=True, text=True)
    if res.returncode != 0:
        return False, res.stderr
    return True, "OK"

def main():
    if len(sys.argv) < 3:
        print("Usage: python supervisor.py <file> <instruction>")
        sys.exit(1)
        
    filename = sys.argv[1]
    user_instruction = sys.argv[2]
    
    if not os.path.exists(filename):
        print(f"File {filename} not found.")
        sys.exit(1)
        
    with open(filename, "r", encoding="utf-8") as f:
        original_content = f.read()
        
    print(f"Sending prompt to {MODEL}...")
    ai_response = call_ai(user_instruction, original_content)
    
    print("Applying patch...")
    new_content, err = apply_patch(original_content, ai_response)
    if err:
        print(f"Failed: {err}")
        print("AI Response:\n", ai_response)
        sys.exit(1)
        
    with open(filename, "w", encoding="utf-8") as f:
        f.write(new_content)
        
    print("Testing patched code...")
    passed, test_msg = test_code(filename)
    
    if not passed:
        print("Test failed! Syntax error found:")
        print(test_msg)
        print("Rolling back changes...")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(original_content)
        subprocess.run(["git", "checkout", filename], capture_output=True)
        print("Rollback complete. File is safe.")
    else:
        print("Test passed! Changes committed.")
        subprocess.run(["git", "add", filename])
        subprocess.run(["git", "commit", "-m", f"Auto-patch: {user_instruction}"], capture_output=True)

if __name__ == "__main__":
    main()
