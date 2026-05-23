# Model Card — Sentiment Classification API

## Model Details
Name : Twitter-roBERTa-base for Sentiment Analysis - UPDATED (2022)
Source : 

    camacho-collados-etal-2022-tweetnlp

```macho-collados, Jose  and
      Rezaee, Kiamehr  and
      Riahi, Talayeh  and
      Ushio, Asahi  and
      Loureiro, Daniel  and
      Antypas, Dimosthenis  and
      Boisson, Joanne  and
      Espinosa Anke, Luis  and
      Liu, Fangyu  and
      Mart{\'\i}nez C{\'a}mara, Eugenio" and others,
    booktitle = "Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing: System Demonstrations"
```

link : [TweetEval](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest#:~:text=reference%20paper%20is-,TweetEval,-.%20This%20model%20is)

The original Twitter-based RoBERTa model can be found [here](https://huggingface.co/cardiffnlp/twitter-roberta-base-2021-124m)

Model ID : cardiffnlp/twitter-roberta-base-sentiment-latest

## Intended Use
Classifying sentiment of short English text
(it was trained on tweets). 
Outputs: one of three labels + a score. 

## Training Data
~124M tweets, Jan 2018–Dec 2021, English.

## Out-of-Scope / Not Intended Use
In my opinion the model cannot be used for long texts classification as well as professional texts as its intended use was for human like social media texts

 Non English Text is out of scope

## Known Limitations
it's tuned to tweet-style short text so
     it may misread long/formal text; trained up to 2021 so newer slang/context
     it hasn't seen; sarcasm/irony are hard; the three-way label is coarse;
     it reflects biases in its training data. 

## Privacy / Operational Notes
- Input text is recorded in logs.
- Model loads ~500MB into memory; each gunicorn worker holds a copy.

## Metrics
This model was not independently evaluated as part of this project — no custom benchmark was run against a held-out test set. The source model reports performance on the TweetEval sentiment benchmark; see the model's HuggingFace page and the TweetEval paper (cited above) for those figures.