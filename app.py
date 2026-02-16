import streamlit as st
import google.generativeai as genai
from pypdf import PdfReader
import chromadb
import os

# ========================
# API KEY GEMINI
# ========================
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

st.title("📚 Asisten AI Bahtsul Masail")

# ========================
# DATABASE PERMANEN
# ========================
client = chromadb.PersistentClient(path="database")
collection = client.get_or_create_collection("kitab")

# ========================
# LOAD KITAB (HANYA SEKALI)
# ========================
def load_kitab():
    for file in os.listdir("kitab"):
        if file.endswith(".pdf"):
            reader = PdfReader(f"kitab/{file}")
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    collection.add(
                        documents=[text],
                        ids=[f"{file}_{i}"]
                    )

if collection.count() == 0:
    load_kitab()

# ========================
# TANYA JAWAB
# ========================
pertanyaan = st.text_input("Masukkan pertanyaan")

if pertanyaan:
    results = collection.query(
        query_texts=[pertanyaan],
        n_results=5
    )

    context = "\n\n".join(results["documents"][0])

    prompt = f"""
Anda adalah Asisten Bahtsul Masail.

Jawab hanya dari referensi berikut:

{context}

Aturan:
1. Jika ada ibarot shorih, tampilkan teks arab.
2. Jika tidak ada teks eksplisit, lakukan pendekatan fiqih.
3. Jika tidak ditemukan referensi, katakan tidak ditemukan.
"""

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt + "\n\nPertanyaan: " + pertanyaan)

    st.write(response.text)
