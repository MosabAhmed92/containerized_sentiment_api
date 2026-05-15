from transformers import AutoModelForSequenceClassification, AutoTokenizer, AutoConfig


# Load the saved model and tokenizer

def load_model_tokenizer(path):
    model = AutoModelForSequenceClassification.from_pretrained(path)
    model.eval() # setting the model to Evaluation mode - Inference
    tokenizer = AutoTokenizer.from_pretrained(path)
    config = AutoConfig.from_pretrained(path)
    return model, tokenizer, config