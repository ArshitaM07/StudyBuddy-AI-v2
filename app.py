from pypdf import PdfReader
from ollama import chat
import json
import os

# ---------- Persistent memory ----------

memory_file = "memory.json"

if os.path.exists(memory_file):
    with open(memory_file, "r") as f:
        memory = json.load(f)
else:
    memory = []

# ---------- PDF loading ----------

reader = PdfReader("EOQ_L13.pdf")

chunks = []
text = ""

for page in reader.pages:
    page_text = page.extract_text()

    if page_text:
        text += page_text

chunk_size = 300

for i in range(0, len(text), chunk_size):
    chunks.append(text[i:i+chunk_size])


print("Persistent Study Buddy Started!")
print("Type 'exit' to stop")

while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        break


    relevant = chunks[:2]
    context = "\n".join(relevant)

    # Save user message
    memory.append({
        "role":"user",
        "content":question
    })


    response = chat(
        model='phi3:mini',
        messages=[
            {
                "role":"system",
                "content":f"""
                You are a Study Buddy AI.

                Use notes if needed:

                {context}
                """
            }
        ] + memory
    )

    answer = response['message']['content']

    print("\nAgent:",answer)

    # Save AI response
    memory.append({
        "role":"assistant",
        "content":answer
    })


    # Save memory permanently
    with open(memory_file,"w") as f:
        json.dump(memory,f)