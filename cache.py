import os
import json
import hashlib

class EmbeddingCache:
    def __init__(self, cache_path="cache_embeddings.json"):
        self.cache_path = cache_path
        self.cache = {}
        self._load_cache()

    def _normalize_text(self, text):
        return text.strip().lower()

    def _get_key(self, text):
        norm_text = self._normalize_text(text)
        return hashlib.md5(norm_text.encode('utf-8')).hexdigest()

    def _load_cache(self):
        if os.path.exists(self.cache_path):
            with open(self.cache_path, "r", encoding="utf-8") as f:
                try:
                    self.cache = json.load(f)
                    print(f"🔁 Cache chargé depuis {self.cache_path} ({len(self.cache)} entrées)")
                except json.JSONDecodeError:
                    print("⚠️ Fichier de cache corrompu. Réinitialisation.")
                    self.cache = {}

    def _save_cache(self):
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump(self.cache, f)

    def get(self, text):
        key = self._get_key(text)
        return self.cache.get(key, None)

    def set(self, text, embedding):
        key = self._get_key(text)
        if isinstance(embedding, list):
            self.cache[key] = embedding  # déjà sérialisable
        else:
            self.cache[key] = embedding.tolist()  # conversion si NumPy/torch
        self._save_cache()

    def contains(self, text):
        key = self._get_key(text)
        return key in self.cache
