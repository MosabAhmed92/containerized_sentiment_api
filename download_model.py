from transformers import AutoModelForSequenceClassification, AutoTokenizer
# from huggingface_hub import hf_hub_download


def load_save_model():
    """ This Function Runs Once, to save the Model and the Tokenizer locally """
    MODEL_REPO = f"cardiffnlp/twitter-roberta-base-sentiment-latest"

    model = AutoModelForSequenceClassification.from_pretrained(MODEL_REPO)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_REPO)


    model.save_pretrained("./models/classifier1")
    tokenizer.save_pretrained("./models/classifier1")
    print("Model and Tokenizer Saved ... ")


load_save_model()

# if __name__ == '__main__':
#     load_save_model()
#     print('Sucessful Load and save ... you can find the files on project directory')




