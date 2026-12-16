# Rice, Maize, and Wheat Datasets — Verification & Acquisition

| Crop | Dataset | Source URL | Status |
| :--- | :--- | :--- | :--- |
| **Maize (Corn)** | PlantVillage (4 Maize classes) | https://github.com/spMohanty/PlantVillage-Dataset | **Trained in v3** (`models/plant_disease_mobilenetv2_v3_field.keras`) |
| **Rice (Paddy)** | RiceLeafDiseaseBD | https://data.mendeley.com/datasets/86s4jzj2m4/3 | External download required (Mendeley Data) |
| **Rice (Paddy)** | Rice Leaf Bacterial & Fungal Disease | https://data.mendeley.com/datasets/hx6f852hw4/2 | External download required (Mendeley Data) |
| **Wheat** | Wheat Fungi Diseases Dataset | https://wfd.sysbio.ru/ | External download required (verify licence/terms) |
| **Wheat** | Open Plant Image Archive (OPIA) | https://ngdc.cncb.ac.cn/opia/dataset/datasets?dataId=16 | External download required |

> **Note:** Raw Rice and Wheat image datasets are not stored in this repository. Use `scripts/prepare_v4_datasets.py` on a GPU environment (e.g. Google Colab) to validate, deduplicate (`perceptual_hash`), and split downloaded datasets before training.
