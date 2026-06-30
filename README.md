# Hybrid Music Recommendation System (Hibrit Müzik Öneri Motoru)

Bu proje, Doğal Dil İşleme (NLP) ve ses sinyali işleme teknolojilerini harmanlayarak, kullanıcıların duygusal bağlamlarına ve müzikal tercihlerine göre kişiselleştirilmiş şarkı önerileri sunan yapay zeka tabanlı bir hibrit öneri motorudur. 

Kocaeli Üniversitesi Bilgisayar Mühendisliği bitirme projesi kapsamında **Mehmet Hüseyin Alptekin**, **Mustafa Peker** ve **Canberk Düşmez** tarafından geliştirilmiştir.

## 🚀 Mimariler ve Teknolojiler
Sistem, metinsel ve işitsel verileri eşzamanlı olarak analiz eden iki ana derin öğrenme mimarisinden oluşmaktadır:
* **BERT (Bidirectional Encoder Representations from Transformers):** Şarkı sözlerinin ve metinsel verilerin semantik/duygusal analizini gerçekleştirmek için kullanılmıştır.
* **MLP (Multi-Layer Perceptron):** Karmaşık ses özelliklerinin (audio features) yapılandırılmış veriler üzerinden sınıflandırılması ve örüntü tanıma işlemleri için tasarlanmıştır.
* **Geliştirme Ortamı:** Python 3.13, PyTorch / TensorFlow, Scikit-learn, Hugging Face Transformers.

## 🧠 Sistemin Çalışma Mantığı ve Sonuçlar
Geleneksel öneri sistemlerinin aksine (sadece işbirlikçi filtreleme - collaborative filtering), bu proje **İçerik Tabanlı (Content-Based)** derin bir analiz yapar. 

Sistem, şarkıların hem liriksel (söz) derinliğini hem de akustik yapısını vektör uzayında birleştirir. Sistem, karmaşık eğitim logları üzerinden değil, nihai kullanıcı deneyimi üzerinden optimize edilmiştir. Modelin metin ve ses özniteliklerini başarıyla birleştirmesi, geleneksel tek modlu öneri sistemlerine kıyasla çok daha tutarlı ve duygu durumuna uygun müzik listeleri üretmesini sağlamıştır.

## 📂 Proje Yapısı ve Veri Seti
* `app.py`: Kullanıcıların sistemle etkileşime girdiği ana uygulama / arayüz dosyası.
* `engine.py`: Hibrit modelin çekirdek mantığını, veri işleme ve öneri algoritmalarını barındıran motor dosyası.
* `dataset.csv`: Modelin eğitimi ve test edilmesi için özel olarak hazırlanmış veri seti. İçerisinde şarkılara ait metinsel veriler (sözler/duygu etiketleri) ve akustik öznitelikler (tempo, enerji vb.) barındırır.
* `requirements.txt`: Gerekli kütüphanelerin listesi.

## ⚙️ Kurulum (Installation)
Projeyi yerel ortamınızda çalıştırmak için aşağıdaki adımları izleyin:

1. Repoyu bilgisayarınıza klonlayın:
```bash
git clone [https://github.com/alptekinmh/Hybrid-Music-Recommendation.git](https://github.com/alptekinmh/Hybrid-Music-Recommendation.git)
cd Hybrid-Music-Recommendation
