# %%
import torch
from tqdm import tqdm
import plotly.express as px
import pandas as pd

from datasets import load_dataset
from transformer_lens import HookedTransformer
from sae_lens import SAE

from transformer_lens.utils import tokenize_and_concatenate
import os
# os.environ["CUDA_VISIBLE_DEVICES"] = "3"
device="cuda"

# %%

model_name = "gemma-2-2b"
model = HookedTransformer.from_pretrained(model_name, device=device, dtype=torch.bfloat16)
sae, cfg_metadata, sparsity = SAE.from_pretrained(
    # release="gemma-scope-2b-pt-res",  # see other options in sae_lens/pretrained_saes.yaml
    # sae_id="layer_22/width_16k/average_l0_72",  # won't always be a hook point
    release = "gemma-scope-2b-pt-res-canonical",
    sae_id="layer_22/width_16k/canonical",  # won't always be a hook point
    device=device,
)

# %%
text = "His desire to see the world has taken him to countries around the world and given him the opportunity to report for some of the top news organizations. Now he Joined Reagents Global Market."
tokens = model.to_tokens(text)
# print(len(tokens[0]))

# text_tokens = model.to_str_tokens(tokens[0])
# # print('\n'.join(text_tokens))
# with torch.no_grad():
#     logits, cache = model.run_with_cache(tokens, prepend_bos=True)
#     feature_acts = sae.encode(cache[cfg_metadata['hook_name']])

# cache[cfg_metadata['hook_name']].shape

# %%
from sae_lens.analysis.neuronpedia_integration import get_neuronpedia_feature
# from collections import Counter


def get_sae_features(statement):
    tokens = model.to_tokens(statement)
    text_tokens = model.to_str_tokens(tokens[0])
    print(text_tokens)
    with torch.no_grad():
        logits, cache = model.run_with_cache(tokens, prepend_bos=True)
        feature_acts = sae.encode(cache[cfg_metadata['metadata']['hook_name']][0].mean(dim=0).unsqueeze(0))

    # top_k=50
    # max_acts_per_feature = feature_acts.max(dim=1)[0].squeeze()  # [n_features]
    # top_features = torch.topk(max_acts_per_feature, top_k)


    my_data = []
    # for feature_id, value in zip(top_features.indices.tolist(), top_features.values.tolist()):
    threshold = 0.0  # adjust as needed
    # active_features = torch.where(feature_acts.max(dim=1)[0].squeeze() > threshold)[0]
    feature_acts_pooled = feature_acts.mean(dim=0).squeeze()  # (n_features,)
    active_features = torch.where(feature_acts_pooled > threshold)[0]
    for feature_id in tqdm(active_features):
        # Find where this feature activated most in your text
        # max_pos = feature_acts[0, :, feature_id].argmax().item()
        # max_activation = feature_acts[0, max_pos, feature_id].item()
        # max_pos = feature_acts[:, feature_id].argmax().item()
        max_activation = feature_acts_pooled[feature_id].item()
        
        # if max_pos>0:
        # feature_data = get_neuronpedia_feature(feature=feature_id, layer=22, model='gemma-2-2b', dataset="gemmascope-res-16k")
        
        my_data.append(dict(
            feat_id= feature_id.item(),
            # feat_desc = feature_data['explanations'][0]['description'] if len(feature_data['explanations']) > 0 else '',
            max_act_value=max_activation,
            # max_act_pos = max_pos,
            # max_act_token=f'"{text_tokens[max_pos]}"', 
        ))
    return my_data

feat_data = get_sae_features(text)

feat_df = pd.DataFrame(feat_data)
print(feat_df)
feat_df.to_csv("Sample_sae_feat_data.csv", index=False)



