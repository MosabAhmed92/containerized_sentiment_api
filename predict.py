import numpy as np
from scipy.special import softmax
import torch


def predict_text(text, model, tokenizer, config):
   id2label = config.id2label
   encoded_text = tokenizer(text, return_tensors = "pt")
   with torch.no_grad():
      output = model(**encoded_text)

   output_array = output['logits'][0].detach().numpy()
   scores = softmax(output_array)

   max_score = scores.max().item()
   max_id = np.argmax(scores)
   label = id2label[max_id].capitalize()

   return label, max_score