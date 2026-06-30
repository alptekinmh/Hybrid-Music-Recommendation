import os, pickle, numpy as np, pandas as pd, torch, tensorflow as tf
from transformers import BertTokenizer, AutoModel
from sklearn.metrics.pairwise import cosine_similarity

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

class SongRecommenderEngine:
    def __init__(self, base_dir=None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if base_dir is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        
        model_dir = os.path.join(base_dir, 'saved_model')
        self.dataset_path = os.path.join(model_dir, 'dataset.csv')
        self.model_path = os.path.join(model_dir, 'emotion_model_v1.keras')
        self.scaler_path = os.path.join(model_dir, 'scaler.pkl')
        self.le_path = os.path.join(model_dir, 'label_encoder.pkl')
        self.bert_dir = os.path.join(model_dir, 'bert_tokenizer')
        self.vectors_path = os.path.join(model_dir, 'hybrid_vectors.npy')

        self._load_models()
        self._load_database()

    def _load_models(self):
        print("Modeller yükleniyor...")
        self.model = tf.keras.models.load_model(self.model_path)
        with open(self.scaler_path, 'rb') as f: self.scaler = pickle.load(f)
        with open(self.le_path, 'rb') as f: self.le = pickle.load(f)
        self.tokenizer = BertTokenizer.from_pretrained(self.bert_dir)
        self.bert_model = AutoModel.from_pretrained('bert-base-multilingual-cased').to(self.device)
        self.bert_model.eval()

    def label_emotion_detailed(self, row):
        # Senin Colab'daki 8 sınıflı duygu mantığın
        v, e = row['valence'], row['energy']
        if v >= 0.6 and e >= 0.6: return "Euphoric/Energetic"
        elif v >= 0.5 and e >= 0.4: return "Happy/Upbeat"
        elif v < 0.4 and e >= 0.7: return "Angry/Aggressive"
        elif v < 0.5 and e >= 0.5: return "Tense/Anxious"
        elif v < 0.3 and e < 0.4: return "Depressed/Dark"
        elif v < 0.5 and e < 0.5: return "Sad/Melancholic"
        elif v >= 0.7 and e < 0.4: return "Peaceful/Zen"
        else: return "Chill/Relaxed"

    def _load_database(self):
        print("Veritabanı işleniyor...")
        self.df = pd.read_csv(self.dataset_path)
        self.df.columns = self.df.columns.str.strip().str.lower()
        
        # EĞER emotion_label yoksa, otomatik oluştur
        if 'emotion_label' not in self.df.columns:
            print("Duygu etiketleri hesaplanıyor...")
            self.df['emotion_label'] = self.df.apply(self.label_emotion_detailed, axis=1)
        
        self.vectors = np.load(self.vectors_path)
        print(f"✅ {len(self.df)} şarkılık veritabanı hazır.")

    def recommend(self, song_name, features, top_n=10):
        inputs = self.tokenizer([song_name], return_tensors="pt", padding=True, truncation=True, max_length=32).to(self.device)
        with torch.no_grad(): bert_out = self.bert_model(**inputs)
        bert_emb = bert_out.last_hidden_state[:, 0, :].cpu().numpy()

        num_scaled = self.scaler.transform(np.array([features]))
        probs = self.model.predict([bert_emb, num_scaled], verbose=0)
        
        target_vec = np.hstack([probs * 2.0, num_scaled])
        scores = cosine_similarity(target_vec, self.vectors).flatten()
        idxs = scores.argsort()[-(top_n+1):][::-1]
        
        recs = []
        for i in idxs:
            name = str(self.df.iloc[i]['track_name'])
            if name.lower().strip() == song_name.lower().strip(): continue
            recs.append({"name": name, "mood": self.df.iloc[i]['emotion_label'], "match": float(scores[i]*100)})
            if len(recs) >= top_n: break
            
        return {"mood": self.le.inverse_transform([np.argmax(probs)])[0], "recommendations": recs}