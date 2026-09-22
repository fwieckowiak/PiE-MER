from utils import process_dataset, set_seed
import sys
import os
import torch
import json
import numpy as np

# ===== IMPORTS FROM PROJECT =====
PATH_TO_MMLNET = "../../dev_MML-Net"  
sys.path.append(PATH_TO_MMLNET + "/model_parts")
sys.path.append(PATH_TO_MMLNET + "/training")
sys.path.append(PATH_TO_MMLNET + " /data")

PATH_TO_DATASET = "../../../DATA_CHAINE_OEB/PatentME-Datasets/processed_data_v1"
PATH_TO_VOCAB = PATH_TO_DATASET + "/vocab.json"

PATH_TO_RUN_DIR = PATH_TO_MMLNET + "/runs/MathsOCRv1"



from encoders import ViTEncoder
from decoders import TransformerDecoder
from encoder_decoder import EncoderDecoder
from tokenizer import Vocabulary

# ===== DEVICE =====
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# ===== GLOBALS (loaded once) =====
vocab = None
config_json = None


# ===== TOKEN → STRING =====
def tokens_to_string(tokens, vocab):
    words = []
    for t in tokens:
        if t == vocab.token_to_id["<EOS>"]:
            break
        if t not in [vocab.token_to_id["<PAD>"], vocab.token_to_id["<SOS>"]]:
            words.append(vocab.id_to_token[t])
    return "".join(words)


# ===== GREEDY DECODING =====
def greedy_decode(model, images, max_len, start_token, end_token):
    model.eval()
    images = images.to(device)

    with torch.no_grad():
        encoder_out = model.encoder(images)

        ys = torch.ones(images.size(0), 1).fill_(start_token).long().to(device)

        for _ in range(max_len - 1):
            out = model.decoder(encoder_out, ys)
            prob = out[-1, :, :]
            next_word = torch.argmax(prob, dim=1).unsqueeze(1)

            ys = torch.cat([ys, next_word], dim=1)

            if (next_word == end_token).all():
                break

    return ys


# ===== PREDICT FUNCTION =====
def predict(image, model):
    try:
        # image expected as tensor (C,H,W) → add batch dim
        #but image is a PngImageFile !! → need to convert to tensor
        image = image.convert("RGB")
        image = torch.from_numpy(np.array(image)).permute(2, 0, 1).float() / 255.0
        #resize tthe image to 224 224
        image = torch.nn.functional.interpolate(image.unsqueeze(0), size=(224, 224), mode='bilinear', align_corners=False).squeeze(0)
        image = image.unsqueeze(0).to(device)

        pred_tokens = greedy_decode(
            model,
            image,
            max_len=config_json["decoder"]["max_len"],
            start_token=vocab.token_to_id["<SOS>"],
            end_token=vocab.token_to_id["<EOS>"]
        )[0].cpu().tolist()

        prediction = tokens_to_string(pred_tokens, vocab)

        return prediction, None

    except Exception as e:
        return None, str(e)


# ===== LOAD MODEL (REQUIRED) =====
def load_model():
    global vocab, config_json

    run_dir = PATH_TO_RUN_DIR 

    # find best model
    files = os.listdir(run_dir)
    best_model_file = [f for f in files if f.startswith("best_model_epoch_")][0]
    best_model_path = os.path.join(run_dir, best_model_file)

    epoch_best = int(best_model_file.split("_")[3].split(".")[0])
    config_path = os.path.join(run_dir, f"config_epoch_{epoch_best}.json")
    config_json = json.load(open(config_path))

    # vocab
    vocab_path = PATH_TO_VOCAB
    vocab = Vocabulary(vocab_path)
    vocab_size = len(vocab)

    # model
    encoder = ViTEncoder(config_json["encoder"]).to(device)
    decoder = TransformerDecoder(config_json["decoder"], vocab_size=vocab_size).to(device)
    model = EncoderDecoder(encoder, decoder).to(device)

    model.load_state_dict(torch.load(best_model_path, map_location=device))
    model.eval()

    return model


# ===== MAIN =====
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python YourOCR_model.py <path_to_dataset> <output_dir>")
        sys.exit(1)

    path_to_dataset = sys.argv[1]
    output_dir = sys.argv[2]
    report_dir = "reports"

    os.makedirs(report_dir, exist_ok=True)
    set_seed(42)

    model_instance = load_model()

    process_dataset(
        path_to_dataset=path_to_dataset,
        output_dir=output_dir,
        model_func=predict,
        report_dir=report_dir,
        model_instance=model_instance
    )