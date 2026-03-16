"""
Қосымша утилиталар
"""

import numpy as np


def calculate_bmi(weight_kg, height_m):
    """BMI есептеу"""
    return weight_kg / (height_m ** 2)


def get_bmi_category(bmi):
    """BMI санатын анықтау"""
    if bmi < 18.5:
        return {
            'category': 'Аз салмақ',
            'color': 'blue',
            'advice': 'Салмақ қосу керек'
        }
    elif 18.5 <= bmi < 25:
        return {
            'category': 'Нормалды',
            'color': 'green',
            'advice': 'Денсаулық жақсы'
        }
    elif 25 <= bmi < 30:
        return {
            'category': 'Артық салмақ',
            'color': 'orange',
            'advice': 'Салмақ төмендеу керек'
        }
    else:
        return {
            'category': 'Семіздік',
            'color': 'red',
            'advice': 'Міндетті түрде дәрігерге қаралу керек'
        }


def get_glucose_category(glucose):
    """Глюкоза санатын анықтау"""
    if glucose < 100:
        return {
            'category': 'Норма',
            'color': 'green',
            'risk': 'Төмен'
        }
    elif 100 <= glucose < 126:
        return {
            'category': 'Предиабет',
            'color': 'orange',
            'risk': 'Орташа'
        }
    else:
        return {
            'category': 'Диабет',
            'color': 'red',
            'risk': 'Жоғары'
        }


def get_blood_pressure_category(bp):
    """Қан қысымы санатын анықтау"""
    if bp < 80:
        return {
            'category': 'Норма',
            'color': 'green'
        }
    elif 80 <= bp < 90:
        return {
            'category': 'Жоғары',
            'color': 'orange'
        }
    else:
        return {
            'category': 'Гипертония',
            'color': 'red'
        }


def generate_health_report(input_data, prediction_result):
    """Денсаулық есебін генерациялау"""
    
    report = {
        'patient_data': input_data,
        'prediction': prediction_result,
        'categories': {
            'bmi': get_bmi_category(input_data.get('bmi', 25)),
            'glucose': get_glucose_category(input_data.get('glucose', 100)),
            'blood_pressure': get_blood_pressure_category(input_data.get('blood_pressure', 70))
        },
        'recommendations': []
    }
    
    # Ұсыныстарды қосу
    if input_data.get('glucose', 0) > 100:
        report['recommendations'].append("Қантты шектеу керек")
    
    if input_data.get('bmi', 0) > 25:
        report['recommendations'].append("Салмақ төмендеу керек")
    
    if input_data.get('blood_pressure', 0) > 80:
        report['recommendations'].append("Тұзды шектеу керек")
    
    if input_data.get('age', 0) > 45:
        report['recommendations'].append("Жиірек тексерілу керек")
    
    return report


def get_diabetes_info():
    """Диабет туралы ақпарат"""
    return {
        'types': {
            'type1': {
                'name': '1 типті диабет',
                'description': 'Инсулинге тәуелді диабет',
                'age': 'Көбінесе балалар мен жасөспірімдер',
                'treatment': 'Инсулин инъекциялары'
            },
            'type2': {
                'name': '2 типті диабет',
                'description': 'Инсулинге тәуелсіз диабет',
                'age': 'Көбінесе ересектер',
                'treatment': 'Диета, дәрілер, жаттығу'
            },
            'gestational': {
                'name': 'Гестационды диабет',
                'description': 'Жүктілік кезіндегі диабет',
                'age': 'Жүкті әйелдер',
                'treatment': 'Диета, инсулин (қажет болса)'
            }
        },
        'symptoms': [
            'Ұзақ сусау',
            'Жиі дәрет',
            'Шаршау',
            'Көргеніңіздің нашарлауы',
            'Жаралардың баяу жазылуы',
            'Салмақтың өзгеруі'
        ],
        'complications': [
            'Жүрек-қан тамырлары аурулары',
            'Бүйрек жеткіліксіздігі',
            'Көргеніктің нашарлауы',
            'Нерв жүйесінің зақымдануы',
            'Аяқтың проблемалары'
        ],
        'prevention': [
            'Теңгерілген тамақтану',
            'Дене белсенділігі',
            'Салмақты бақылау',
            'Тұзды шектеу',
            'Темекіден бас тарту',
            'Стрессті басқару'
        ]
    }


def validate_input(data):
    """Енгізілген деректерді тексеру"""
    errors = []
    
    if data.get('glucose', 0) < 50 or data.get('glucose', 0) > 500:
        errors.append("Глюкоза мәні 50-500 аралығында болуы керек")
    
    if data.get('blood_pressure', 0) < 40 or data.get('blood_pressure', 0) > 200:
        errors.append("Қан қысымы 40-200 аралығында болуы керек")
    
    if data.get('bmi', 0) < 10 or data.get('bmi', 0) > 60:
        errors.append("BMI 10-60 аралығында болуы керек")
    
    if data.get('age', 0) < 18 or data.get('age', 0) > 100:
        errors.append("Жас 18-100 аралығында болуы керек")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }
