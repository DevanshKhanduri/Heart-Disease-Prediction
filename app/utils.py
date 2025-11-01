def encode_sex(sex):
    return 1 if sex.lower() == 'male' else 0

def encode_yes_no(value):
    return 1 if value.strip().lower() == 'yes' else 0

def one_hot_chestpain(cpt):
    return {
        'ChestPainType_ASY': int(cpt=='ASY'),
        'ChestPainType_ATA': int(cpt=='ATA'),
        'ChestPainType_NAP': int(cpt=='NAP'),
        'ChestPainType_TA': int(cpt=='TA')
    }

def one_hot_recg(recg):
    return {
        'RestingECG_LVH': int(recg=='lvh'),
        'RestingECG_Normal': int(recg=='normal'),
        'RestingECG_ST': int(recg=='sta')
    }

def one_hot_sts(sts):
    return {
        'ST_Slope_Down': int(sts.lower()=='down'),
        'ST_Slope_Flat': int(sts.lower()=='flat'),
        'ST_Slope_Up': int(sts.lower()=='up')
    }

def generate_advice(bp, chol, oldpeak):
    advice = []
    if bp > 140:
        advice.append("⚠️ High blood pressure detected: Monitor regularly.")
    if chol > 200:
        advice.append("⚠️ High cholesterol: Consider diet modifications.")
    if oldpeak > 2:
        advice.append("⚠️ ST depression indicates possible heart stress: Consult your doctor.")
    return advice

def risk_level(prob):
    if prob < 0.3:
        return "Low risk"
    elif prob < 0.7:
        return "Moderate risk"
    else:
        return "High risk"
