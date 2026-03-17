import google.generativeai as genai

genai.configure(api_key="AIzaSyCthyrXofpopI2nEOTi5zxQpYMaHGG50cA")
try:
    models = genai.list_models()
    print("Danh sach model:")
    found = False
    for m in models:
        if 'generateContent' in m.supported_generation_methods:
            print("-", m.name)
            found = True
    if not found:
        print("Khong tim thay.")
except Exception as e:
    print(f"Loi: {e}")
