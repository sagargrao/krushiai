# Test image attribution

The five `plantdoc_*.jpg` images come from the **PlantDoc** dataset test split
(Singh D. et al., "PlantDoc: A Dataset for Visual Plant Disease Detection", CoDS-COMAD 2020,
https://github.com/pratikkayal/PlantDoc-Dataset). The dataset is licensed under **CC BY 4.0**.
For the tests they were resized so the longest side is 512 px and re-saved as JPEG (quality 88).

| Fixture | PlantDoc folder / file |
|---|---|
| plantdoc_tomato_late_blight.jpg | test/Tomato leaf late blight/636368370164094909-late-blight-15-.jpg |
| plantdoc_corn_common_rust.jpg | test/Corn rust leaf/0796.39maizerust.jpg |
| plantdoc_apple_scab.jpg | test/Apple Scab Leaf/052609%20Hartman%20Crabapple%20scab%20single%20leaf.JPG.jpg |
| plantdoc_potato_early_blight.jpg | test/Potato leaf early blight/earlyblightpotato.jpg |
| plantdoc_bell_pepper_healthy.jpg | test/Bell_pepper leaf/10148582-green-leaf-of-pepper.jpg |

These are regression fixtures, not an accuracy benchmark. They were chosen because the
active model classifies them correctly. See outputs/model_comparison.json for the real
evaluation on all 236 test images.
