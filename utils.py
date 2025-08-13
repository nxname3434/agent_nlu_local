import torch.nn as nn
import torch.nn.functional as F
import time
from sentence_transformers import SentenceTransformer


b=time.time()
model = SentenceTransformer('all-MiniLM-L6-v2')
a=time.time()
print("temps de chargement du modèle:", a - b)


class IntentClassifier(nn.Module):
    def __init__(self, embedding_dim, num_classes):
        super().__init__()
        self.linear = nn.Linear(embedding_dim, num_classes)

    def forward(self, embeddings):
        logits = self.linear(embeddings)
        probas = F.softmax(logits, dim=1)
        return probas
