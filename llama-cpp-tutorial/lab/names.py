import base64, json, pathlib, urllib.request

URL = "http://localhost:9931/v1/chat/completions"
ASK = "Name this photo in 3 to 5 words, lowercase, with dashes. Reply with the name only."

for photo in sorted(pathlib.Path("photos").glob("IMG_*.jpg")):
    picture = base64.b64encode(photo.read_bytes()).decode()
    question = [{"type": "text", "text": ASK},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + picture}}]
    body = {"model": "ggml-org/Qwen3.5-4B-GGUF:Q4_K_M", "messages": [{"role": "user", "content": question}],
            "chat_template_kwargs": {"enable_thinking": False}}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    answer = json.load(urllib.request.urlopen(request))
    name = answer["choices"][0]["message"]["content"].strip()
    print(photo.name, "->", name + ".jpg")
    photo.rename(photo.with_name(name + ".jpg"))
