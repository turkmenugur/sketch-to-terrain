# Sketch-to-Terrain DiT

Birkaç çizgiyle tarif edilen araziden uydu görünümlü bir resim ve yükseklik haritası üreten, sıfırdan eğittiğim küçük bir diffusion transformer.

**Model:** [huggingface.co/trkmnu/sketch-to-terrain-dit](https://huggingface.co/trkmnu/sketch-to-terrain-dit)

![Modelin ürettiği adanın 3D render'ı](assets/cover.png)

*Model çıktısı, Blender'da sahnelendi (deniz ve ışık elle eklendi).*

| Parametre | Eğitim | Çıktı | Maliyet |
|---|---|---|---|
| 33,6M | 40.000 adım, rectified flow | 128×128 RGB + yükseklik | ~22 Colab CU |

## Eskizden sonuca

![Dört eskiz ve modelin ürettiği RGB, yükseklik ve gölgeli kabartma](assets/demo_grid.png)

Her satır 6 seed arasından seçildi. Yükseklik haritaları Gaussian filtreyle yumuşatıldı.

## Gürültüden araziye

![Gürültünün adım adım araziye dönüşmesi](assets/denoise.gif)

## 3D görünüm

![Adanın çevresinde dönen kamera](assets/turntable.gif)

## Nasıl çalışıyor

- **Veri:** [GeoMeld](https://huggingface.co/datasets/vimageiitb/GeoMeld) (Apache 2.0): Sentinel-2 uydu görüntüleri ve ASTER yükseklik verisi.
- **Girdi:** sırt çizgisi, kaba yükseklik ve su ipuçları. Eskizler eğitim sırasında sentetik olarak üretilir.
- **Model:** patch 8, boyut 384, 12 DiT bloğu, 6 head; bilinear upsampling decoder.
- **Kayıp:** hız (velocity) MSE'si ve yükseklik için ek eğim kaybı.
- **Dışa aktarım:** safetensors, CoreML (cihazda henüz test edilmedi) ve `.obj` mesh.

## Sınırlamalar

- Çözünürlük 128×128.
- Tek sırt çizgisi çoğu zaman sırt yerine yamaç olarak yorumlanıyor.
- Krater çevresinde eskizde olmayan çıkıntılar oluşabiliyor.
- Gerçek insan eskizleriyle fine-tune yapılmadı.

## Dosyalar

| Dosya | İş | Colab runtime |
|---|---|---|
| `01_prepare_data_cpu.ipynb` | Veriyi indirir, filtreler, Drive'a shard'lar | CPU |
| `02_train_terrain_dit.ipynb` | Overfit testi ve ana eğitim | T4 / L4 |
| `03_inference_and_finetune.ipynb` | Örnek üretimi, 3D çıktı, dışa aktarım | T4 |
| `blender/render.py` | Kapak görselini ve dönen videoyu render eder | Yerel Blender |

Notebook'lar sırayla çalıştırılır. Render için `blender/` klasöründe:

```bash
blender -b --python render.py -- still
blender -b --python render.py -- anim
```

## Lisans

Kod [MIT](LICENSE) lisanslıdır. Eğitim verisi GeoMeld kendi lisansına (Apache 2.0) tabidir.
