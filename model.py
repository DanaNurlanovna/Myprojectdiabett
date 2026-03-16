"""
Машиналық оқыту моделі - Қант диабетін диагностикалау
Diabetes Prediction ML Model
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import os

class DiabetesPredictor:
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_names = [
            'Жүктіліктер саны',
            'Глюкоза концентрациясы',
            'Қан қысымы (диастолалық)',
            'Тері қалыңдығы',
            'Инсулин деңгейі',
            'Дене массасы индексі (BMI)',
            'Диабет туқымқуалау функциясы',
            'Жас'
        ]
        self.is_trained = False
        
    def generate_training_data(self, n_samples=1000):
        """
        Медициналық статистикаға негізделген синтетикалық деректер
        """
        np.random.seed(42)
        
        data = {
            'Жүктіліктер саны': np.random.poisson(2, n_samples),
            'Глюкоза концентрациясы': np.random.normal(120, 30, n_samples),
            'Қан қысымы': np.random.normal(70, 12, n_samples),
            'Тері қалыңдығы': np.random.normal(20, 8, n_samples),
            'Инсулин деңгейі': np.random.lognormal(4, 0.8, n_samples),
            'BMI': np.random.normal(32, 6, n_samples),
            'Диабет туқымқуалау': np.random.normal(0.47, 0.3, n_samples),
            'Жас': np.random.randint(21, 81, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Диабет ықтималдығын есептеу (медициналық формулаға жақын)
        risk_score = (
            (df['Глюкоза концентрациясы'] > 125) * 0.3 +
            (df['BMI'] > 30) * 0.2 +
            (df['Жас'] > 45) * 0.15 +
            (df['Диабет туқымқуалау'] > 0.5) * 0.2 +
            (df['Инсулин деңгейі'] > 100) * 0.15
        )
        
        df['Диабет'] = (risk_score + np.random.normal(0, 0.1, n_samples) > 0.5).astype(int)
        
        return df
    
    def train_models(self, data=None):
        """
        Бірнеше ML модельдерін оқыту
        """
        if data is None:
            data = self.generate_training_data()
            
        X = data.drop('Диабет', axis=1)
        y = data['Диабет']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Масштабтау
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Модельдерді оқыту
        models_config = {
            'Random Forest': RandomForestClassifier(
                n_estimators=200, 
                max_depth=10, 
                min_samples_split=5,
                random_state=42
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=150,
                learning_rate=0.1,
                max_depth=5,
                random_state=42
            ),
            'Logistic Regression': LogisticRegression(
                max_iter=1000,
                C=1.0,
                random_state=42
            )
        }
        
        results = {}
        
        for name, model in models_config.items():
            if name == 'Logistic Regression':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                cv_scores = cross_val_score(model, X_train, y_train, cv=5)
            
            accuracy = accuracy_score(y_test, y_pred)
            
            self.models[name] = {
                'model': model,
                'accuracy': accuracy,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std()
            }
            
            results[name] = {
                'accuracy': accuracy,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std()
            }
        
        self.is_trained = True
        return results
    
    def predict(self, input_data, model_name='Random Forest'):
        """
        Диабет болжамын жасау
        
        Args:
            input_data: dict немесе list - медициналық көрсеткіштер
            model_name: қандай модель қолдану керек
        
        Returns:
            dict - болжам нәтижелері
        """
        if not self.is_trained:
            self.train_models()
        
        if isinstance(input_data, dict):
            input_array = np.array([[
                input_data['pregnancies'],
                input_data['glucose'],
                input_data['blood_pressure'],
                input_data['skin_thickness'],
                input_data['insulin'],
                input_data['bmi'],
                input_data['diabetes_pedigree'],
                input_data['age']
            ]])
        else:
            input_array = np.array([input_data])
        
        model_info = self.models[model_name]
        model = model_info['model']
        
        # Масштабтау (тек Logistic Regression үшін)
        if model_name == 'Logistic Regression':
            input_scaled = self.scaler.transform(input_array)
            probability = model.predict_proba(input_scaled)[0]
        else:
            probability = model.predict_proba(input_array)[0]
        
        prediction = model.predict(input_array)[0]
        
        # Медициналық тәуекел деңгейін анықтау
        risk_level = self._get_risk_level(probability[1])
        
        return {
            'prediction': int(prediction),
            'probability': float(probability[1]),
            'no_diabetes_prob': float(probability[0]),
            'risk_level': risk_level['level'],
            'risk_color': risk_level['color'],
            'risk_description': risk_level['description'],
            'medical_advice': risk_level['advice'],
            'model_confidence': model_info['accuracy']
        }
    
    def _get_risk_level(self, probability):
        """
        Медициналық тәуекел деңгейін анықтау
        """
        if probability < 0.3:
            return {
                'level': 'Төмен тәуекел',
                'color': 'green',
                'description': 'Диабет даму ықтималдығы төмен. Дегенмен, профилактикалық шараларды сақтау маңызды.',
                'advice': [
                    'Денсаулықты сақтау үшін белсенді өмір салтын ұстаныңыз',
                    'Теңгерілген тамақтануды қадағалаңыз',
                    'Жылына 1-2 рет қант деңгейін тексертіп тұрыңыз',
                    'Дене массасын нормада ұстаңыз'
                ]
            }
        elif probability < 0.5:
            return {
                'level': 'Орташа тәуекел',
                'color': 'yellow',
                'description': 'Диабет даму ықтималдығы орташа. Қосымша тексеруден өту керек.',
                'advice': [
                    'Эндокринологқа кеңес алу үшін жүгініңіз',
                    'Қант_tolerance тестін тапсырыңыз',
                    'Тамақтануды қайта қарастырыңыз (қантты азайтыңыз)',
                    'Аптасына кемінде 150 минут жаттығу жасаңыз',
                    'Салмақтың төмендеуіне назар аударыңыз'
                ]
            }
        elif probability < 0.7:
            return {
                'level': 'Жоғары тәуекел',
                'color': 'orange',
                'description': 'Диабет даму ықтималдығы жоғары. Міндетті түрде дәрігерге қаралуыңыз керек.',
                'advice': [
                    'Жедел түрде эндокринологқа қаралыңыз',
                    'Толық қан талдауын жасатыңыз (HbA1c)',
                    'Қатаң диетаны бастаңыз',
                    'Күнделікті қант деңгейін бақылаңыз',
                    'Дәрігер тағайындаған емді қабылдаңыз'
                ]
            }
        else:
            return {
                'level': 'Өте жоғары тәуекел',
                'color': 'red',
                'description': 'Диабеттің дамуына күмән бар. Тез арада маманға қаралуыңыз керек.',
                'advice': [
                    'Тез арада ауруханаға немесе эндокринологқа барыңыз',
                    'Қант деңгейін тез тексерту керек',
                    'Диета және дәрі-дәрмектерді дереу бастау қажет',
                    'Асқазан қантын (HbA1c) тексертіңіз',
                    'Асқынуларды болдырмау үшін ерте диагностика маңызды'
                ]
            }
    
    def get_feature_importance(self, model_name='Random Forest'):
        """
        Модельдің маңызды белгілерін алу
        """
        if not self.is_trained:
            self.train_models()
            
        model = self.models[model_name]['model']
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_[0])
        else:
            return None
            
        return dict(zip(self.feature_names, importances))
    
    def save_model(self, filepath='diabetes_model.pkl'):
        """
        Модельді сақтау
        """
        with open(filepath, 'wb') as f:
            pickle.dump({
                'models': self.models,
                'scaler': self.scaler,
                'is_trained': self.is_trained
            }, f)
    
    def load_model(self, filepath='diabetes_model.pkl'):
        """
        Модельді жүктеу
        """
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
                self.models = data['models']
                self.scaler = data['scaler']
                self.is_trained = data['is_trained']
            return True
        return False


# Модельді тестілеу
if __name__ == '__main__':
    predictor = DiabetesPredictor()
    results = predictor.train_models()
    
    print("=== Модельдердің нәтижелері ===")
    for name, metrics in results.items():
        print(f"\n{name}:")
        print(f"  Точность: {metrics['accuracy']:.3f}")
        print(f"  CV орташа: {metrics['cv_mean']:.3f} (+/- {metrics['cv_std']*2:.3f})")
    
    # Тест болжамы
    test_patient = {
        'pregnancies': 2,
        'glucose': 150,
        'blood_pressure': 80,
        'skin_thickness': 25,
        'insulin': 120,
        'bmi': 35,
        'diabetes_pedigree': 0.5,
        'age': 45
    }
    
    result = predictor.predict(test_patient)
    print("\n=== Тесттік науқас ===")
    print(f"Тәуекел деңгейі: {result['risk_level']}")
    print(f"Ықтималдық: {result['probability']:.2%}")
